/* PFB Backtester shell page. Plain JS, no bundler, no remote asset.
 * Talks to the Rust side only through its commands and the pfb-status event
 * (window.__TAURI__ with withGlobalTauri). Text goes in with textContent, never innerHTML. */
(function () {
  "use strict";

  var CHECK_DELAY_MS = 250;
  var VIEWS = ["loading", "setup", "starting", "error"];

  var tauri = window.__TAURI__;
  var invoke = tauri && tauri.core && tauri.core.invoke;
  var listen = tauri && tauri.event && tauri.event.listen;

  var el = {
    path: document.getElementById("repo-path"),
    form: document.getElementById("setup-form"),
    check: document.getElementById("check-result"),
    start: document.getElementById("btn-start"),
    startingTitle: document.getElementById("starting-title"),
    startingMessage: document.getElementById("starting-message"),
    errorMessage: document.getElementById("error-message"),
    errorTail: document.getElementById("error-tail"),
    retry: document.getElementById("btn-retry"),
    change: document.getElementById("btn-change"),
  };

  var state = {
    savedPath: null,
    defaultPath: "",
    view: "loading",
    pathTouched: false,
    checkSeq: 0,
    checkTimer: null,
    pathValid: false,
    starting: false,
  };

  function reason(err) {
    if (err === null || err === undefined) return "Unknown error";
    if (typeof err === "string") return err;
    if (typeof err.message === "string") return err.message;
    return String(err);
  }

  function show(name) {
    state.view = name;
    VIEWS.forEach(function (v) {
      document.getElementById("view-" + v).hidden = v !== name;
    });
  }

  function setCheck(kind, text) {
    el.check.dataset.state = kind;
    el.check.textContent = text;
  }

  function refreshStartButton() {
    el.start.disabled = !(state.pathValid && !state.starting);
  }

  function noBridge() {
    show("error");
    el.errorMessage.textContent = "The desktop bridge is not available in this window.";
    el.errorTail.hidden = true;
    el.retry.disabled = true;
    el.change.disabled = true;
  }

  /* ---- repository check (live, debounced, stale answers dropped) ---- */

  function runCheck(path) {
    var seq = ++state.checkSeq;
    state.pathValid = false;
    refreshStartButton();
    if (path.trim() === "") {
      setCheck("idle", "Enter the repository folder.");
      return Promise.resolve();
    }
    setCheck("busy", "Checking");
    return invoke("check_repo", { path: path.trim() }).then(
      function (res) {
        if (seq !== state.checkSeq) return;
        state.pathValid = !!(res && res.valid);
        if (state.pathValid) setCheck("ok", "Looks like a usable repository.");
        else setCheck("bad", (res && res.problem) || "This folder is not usable.");
        refreshStartButton();
      },
      function (err) {
        if (seq !== state.checkSeq) return;
        state.pathValid = false;
        setCheck("bad", reason(err));
        refreshStartButton();
      }
    );
  }

  function scheduleCheck() {
    window.clearTimeout(state.checkTimer);
    state.checkTimer = window.setTimeout(function () {
      runCheck(el.path.value);
    }, CHECK_DELAY_MS);
  }

  /* ---- views ---- */

  function showSetup(setup) {
    var pre = (setup && (setup.repo_path || setup.default_path)) || state.defaultPath || "";
    if (!state.pathTouched || el.path.value === "") el.path.value = pre;
    state.starting = false;
    show("setup");
    runCheck(el.path.value);
    el.path.focus();
  }

  function showStarting(message, title) {
    state.starting = true;
    el.startingTitle.textContent = title || "Starting";
    el.startingMessage.textContent = message || "";
    show("starting");
  }

  function showError(message, tail) {
    state.starting = false;
    el.errorMessage.textContent = message || "The backend stopped.";
    var lines = Array.isArray(tail) ? tail : [];
    el.errorTail.textContent = lines.join("\n");
    el.errorTail.hidden = lines.length === 0;
    el.retry.disabled = false;
    el.change.disabled = false;
    show("error");
  }

  function applyStatus(p) {
    if (!p || typeof p !== "object") return;
    if (p.phase === "starting") showStarting(p.message);
    else if (p.phase === "stopping") showStarting(p.message || "Stopping the backend...", "Stopping");
    else if (p.phase === "error") showError(p.message, p.tail);
    else if (p.phase === "setup") showSetup(null);
  }

  /* ---- actions ---- */

  function startWith(path) {
    state.starting = true;
    refreshStartButton();
    showStarting("Starting the backend");
    return invoke("start", { repoPath: path }).then(
      function () {
        state.savedPath = path; // start validates and saves before it spawns
      },
      function (err) {
        showError(reason(err), []);
      }
    );
  }

  function onSubmit(ev) {
    ev.preventDefault();
    if (el.start.disabled) return;
    startWith(el.path.value.trim());
  }

  function onRetry() {
    var path = state.savedPath || el.path.value.trim();
    if (!path) {
      showSetup(null);
      return;
    }
    startWith(path);
  }

  function onChange() {
    if (state.savedPath) {
      state.pathTouched = false;
      el.path.value = state.savedPath;
    }
    showSetup(state.savedPath ? { repo_path: state.savedPath } : null);
  }

  function onQuit() {
    invoke("quit").then(null, function (err) {
      showError(reason(err), []);
    });
  }

  function init() {
    if (!invoke || !listen) {
      noBridge();
      return;
    }
    el.path.addEventListener("input", function () {
      state.pathTouched = true;
      scheduleCheck();
    });
    el.form.addEventListener("submit", onSubmit);
    el.retry.addEventListener("click", onRetry);
    el.change.addEventListener("click", onChange);
    document.getElementById("btn-setup-quit").addEventListener("click", onQuit);
    document.getElementById("btn-error-quit").addEventListener("click", onQuit);

    // Listen first so no event is lost, then ask for the current status (events may have fired already).
    listen("pfb-status", function (ev) {
      applyStatus(ev && ev.payload);
    })
      .then(function () {
        return invoke("get_setup");
      })
      .then(function (setup) {
        state.savedPath = (setup && setup.repo_path) || null;
        state.defaultPath = (setup && setup.default_path) || "";
        if (!state.pathTouched) el.path.value = state.savedPath || state.defaultPath;
        return invoke("status");
      })
      .then(
        function (status) {
          if (status && status.phase === "setup") showSetup({ repo_path: state.savedPath, default_path: state.defaultPath });
          else applyStatus(status);
        },
        function (err) {
          showError(reason(err), []);
        }
      );
  }

  init();
})();
