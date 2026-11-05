# Timing of implementation B's label builder (Stage E.36 B2, LabelCoder2)

Times are America/Vancouver (PDT) from `date` in the run logs (work/LabelCoder2_logs/). Per-date
seconds come from each date's _info json (time.time() inside the worker process). Machine: the
ThinkPad, nice 10, 2 worker processes (RULES36 rule 6), MemAvailable about 10.5 GB at each start.

## Runs

| run | labels | dates | start | end | builder wall | outcome |
|---|---|---|---|---|---|---|
| first real build (code_sha12 82ea8abdd64c; superseded by a comment-only change; folder kept with a SUPERSEDED marker) | F15, F30, F60 | 20 B3 | 19:18:14 | 19:18:18 | 2.7 s | 20 done, 0 stopped, LT2 0 |
| final real build, tables written (code_sha12 2f79e9945403) | F15, F30, F60 | 20 B3 | 19:22:42 | 19:22:45 | 2.4 s | 20 done, 0 stopped, LT2 0 on 60 tables; equal to the first build in all 291,600 cells |
| dry code-path run, no table written, fixture sigma 5.52 ticks for every date (protocol 0.5 standard number; not a measurement, not the TB deliverable; run under 82ea8abdd64c, which differs from 2f79e9945403 in comments only) | T15, T30 | 20 B3 | 19:20:00 | 19:20:04 | 2.9 s | 20 done, 0 stopped, LT2 0 |
| real TB build | T15, T30 | 20 B3 | pending | | | sigma_ZL(D) json from FeatureCoder2 not on disk at return |

The log start/end lines include `uv run` start-up (about 1 s). The first date of each worker
process carries the one-time cost of the calendar, the release calendars and the 641,345 ZL
definition records (about 1.1 s; 2021-08-04 and 2021-08-12 below).

## F15, F30, F60 final real build (2f79e9945403): seconds per date

| date | records | load | book | per label: label build / LT2 recheck | total |
|---|---|---|---|---|---|
| 2021-08-04 | 241240 | 0.139 | 0.944 | F15 0.009/0.014; F30 0.008/0.012; F60 0.008/0.011 | 1.158 |
| 2021-08-12 | 188908 | 0.156 | 0.984 | F15 0.006/0.015; F30 0.008/0.010; F60 0.006/0.009 | 1.206 |
| 2021-08-16 | 173919 | 0.036 | 0.024 | F15 0.006/0.010; F30 0.006/0.009; F60 0.006/0.008 | 0.111 |
| 2021-09-22 | 190695 | 0.037 | 0.024 | F15 0.006/0.011; F30 0.006/0.011; F60 0.007/0.011 | 0.118 |
| 2021-11-11 | 154807 | 0.036 | 0.018 | F15 0.006/0.011; F30 0.006/0.012; F60 0.006/0.011 | 0.112 |
| 2021-12-08 | 185835 | 0.041 | 0.027 | F15 0.006/0.011; F30 0.009/0.019; F60 0.007/0.011 | 0.138 |
| 2022-01-28 | 180928 | 0.036 | 0.021 | F15 0.006/0.009; F30 0.006/0.008; F60 0.006/0.008 | 0.107 |
| 2022-03-25 | 184976 | 0.039 | 0.027 | F15 0.007/0.012; F30 0.007/0.012; F60 0.007/0.011 | 0.128 |
| 2022-04-25 | 200700 | 0.040 | 0.025 | F15 0.007/0.012; F30 0.007/0.011; F60 0.007/0.010 | 0.126 |
| 2022-05-12 | 119058 | 0.032 | 0.018 | F15 0.004/0.010; F30 0.005/0.009; F60 0.005/0.008 | 0.098 |
| 2022-07-19 | 166241 | 0.038 | 0.022 | F15 0.006/0.011; F30 0.006/0.011; F60 0.006/0.011 | 0.118 |
| 2022-10-10 | 181946 | 0.037 | 0.024 | F15 0.006/0.011; F30 0.007/0.011; F60 0.007/0.010 | 0.121 |
| 2022-10-21 | 229082 | 0.042 | 0.035 | F15 0.007/0.006; F30 0.007/0.007; F60 0.007/0.007 | 0.126 |
| 2023-06-07 | 256759 | 0.047 | 0.041 | F15 0.009/0.013; F30 0.009/0.013; F60 0.009/0.012 | 0.162 |
| 2023-07-06 | 213423 | 0.043 | 0.033 | F15 0.007/0.013; F30 0.008/0.013; F60 0.008/0.013 | 0.146 |
| 2023-09-01 | 215219 | 0.035 | 0.033 | F15 0.008/0.013; F30 0.008/0.013; F60 0.008/0.012 | 0.137 |
| 2023-09-07 | 243583 | 0.036 | 0.046 | F15 0.008/0.013; F30 0.008/0.013; F60 0.009/0.012 | 0.154 |
| 2023-12-21 | 143013 | 0.027 | 0.023 | F15 0.005/0.010; F30 0.005/0.010; F60 0.006/0.010 | 0.107 |
| 2024-01-16 | 211788 | 0.037 | 0.032 | F15 0.007/0.011; F30 0.007/0.010; F60 0.007/0.008 | 0.131 |
| 2024-01-22 | 183176 | 0.030 | 0.024 | F15 0.006/0.011; F30 0.006/0.011; F60 0.006/0.010 | 0.114 |

Columns: records loaded (ZL MBP-1 records of D with ts_recv < 13:20:00 CT, E33:L16), load, book
build (P1.2 drops and 0.3 updates), per label the table build and the LT2 brute-force recheck,
and the date total.

## T15, T30 dry code-path run: seconds per date

| date | records | load | book | per label: label build / LT2 recheck | total |
|---|---|---|---|---|---|
| 2021-08-04 | 241240 | 0.143 | 0.990 | T15 0.040/0.013; T30 0.053/0.013 | 1.266 |
| 2021-08-12 | 188908 | 0.156 | 0.964 | T15 0.028/0.010; T30 0.033/0.009 | 1.216 |
| 2021-08-16 | 173919 | 0.034 | 0.028 | T15 0.027/0.011; T30 0.031/0.009 | 0.145 |
| 2021-09-22 | 190695 | 0.033 | 0.030 | T15 0.041/0.012; T30 0.054/0.011 | 0.188 |
| 2021-11-11 | 154807 | 0.033 | 0.029 | T15 0.026/0.011; T30 0.031/0.011 | 0.148 |
| 2021-12-08 | 185835 | 0.034 | 0.030 | T15 0.034/0.012; T30 0.042/0.011 | 0.171 |
| 2022-01-28 | 180928 | 0.034 | 0.042 | T15 0.020/0.008; T30 0.023/0.008 | 0.142 |
| 2022-03-25 | 184976 | 0.034 | 0.032 | T15 0.032/0.011; T30 0.042/0.011 | 0.169 |
| 2022-04-25 | 200700 | 0.037 | 0.049 | T15 0.034/0.012; T30 0.043/0.012 | 0.194 |
| 2022-05-12 | 119058 | 0.030 | 0.021 | T15 0.024/0.009; T30 0.028/0.008 | 0.129 |
| 2022-07-19 | 166241 | 0.032 | 0.027 | T15 0.030/0.011; T30 0.038/0.010 | 0.156 |
| 2022-10-10 | 181946 | 0.031 | 0.027 | T15 0.030/0.011; T30 0.036/0.011 | 0.153 |
| 2022-10-21 | 229082 | 0.035 | 0.038 | T15 0.009/0.005; T30 0.008/0.005 | 0.110 |
| 2023-06-07 | 256759 | 0.037 | 0.037 | T15 0.048/0.013; T30 0.068/0.013 | 0.226 |
| 2023-07-06 | 213423 | 0.037 | 0.038 | T15 0.043/0.012; T30 0.056/0.012 | 0.207 |
| 2023-09-01 | 215219 | 0.033 | 0.031 | T15 0.037/0.012; T30 0.050/0.015 | 0.189 |
| 2023-09-07 | 243583 | 0.037 | 0.042 | T15 0.042/0.013; T30 0.059/0.013 | 0.214 |
| 2023-12-21 | 143013 | 0.032 | 0.028 | T15 0.028/0.012; T30 0.035/0.011 | 0.156 |
| 2024-01-16 | 211788 | 0.034 | 0.036 | T15 0.029/0.011; T30 0.035/0.012 | 0.169 |
| 2024-01-22 | 183176 | 0.032 | 0.028 | T15 0.029/0.011; T30 0.036/0.011 | 0.158 |

## Projection (not a measurement)

About 0.2 s per date for all five labels after start-up, so the 796 OOF dates take roughly
2-3 minutes with 2 processes. Memory per process stays small (one date's records up to 13:20,
about 0.26 M records of 79 bytes, plus the definitions).
