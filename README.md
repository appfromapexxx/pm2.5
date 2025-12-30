# pm2.5

Taiwan pm2.5 realtime data via <https://data.moenv.gov.tw/api>.

## 使用方式（uv）

1. 安裝 uv：<https://github.com/astral-sh/uv>
2. `uv sync`
3. 設定 API 金鑰：`export MOENV_API_KEY=YOUR_KEY`
4. 執行：`uv run python grab_taiwan_pm25.py`

如果遇到 TLS 憑證驗證失敗，可暫時關閉驗證：
`MOENV_SSL_VERIFY=0 uv run python grab_taiwan_pm25.py`

## Environment variables

- `MOENV_API_KEY` (required by the API)
- `MOENV_API_URL` (optional, default: `https://data.moenv.gov.tw/api/v2/aqx_p_432`)
- `MOENV_DATASET` (optional, default: `aqx_p_432`, ignored if `MOENV_API_URL` is set)
- `MOENV_SSL_VERIFY` (optional, default: `1`; set to `0` to disable TLS verification if the API certificate is misconfigured)

![image](https://github.com/appfromapexxx/pm2.5/blob/main/pm2.5.png)

![image](https://github.com/appfromapexxx/pm2.5/blob/main/pm2.5-1.png)
