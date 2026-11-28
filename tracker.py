가져오기 글로브
os 가져오기
가져오기 re
가져오기 추적
numpy를 np로 가져오기
판다를 PD로 가져오기
yfinance를 yf로 가져오기

스톡_리스트 = [
 "NVIDIA", "SK 하이닉스", "005930".KS", "테슬라",
 "VOO", "IVV", "QQQ", "알파벳A", "알파벳B",
 "네이버", "카카오", "SNDK", "사과", "MSFT",
 "meta", "아마존", "AMD", "현대차", "LG전자"
]
LOG_DIR = "stock_range_logs"
RUN_BACKTEST_FIRST = 거짓


def _extract_close_series(원시) -> pd.시리즈:
 원시가 없음 또는 getattr(원시, "빈", 참)인 경우:
 PD 복귀.급수(dtype="float64")
 if is instance(원시, PD).데이터프레임):
 raw.columns에서 "닫힘"인 경우:
 col = raw ["닫기"]
 raw.columns의 elif ("닫기"):
 col = raw [("닫기",))]
 그렇지 않으면:
 close_cols = [str(c)에서 "Close"인 경우 원시 c의 경우 c] columns]
 close_cols가 아니라면:
 PD 복귀.급수(dtype="float64")
 col = 원시 [close_cols[0]]
 if is 인스턴스(col, pd.데이터프레임):
 col = col.iloc[:, 0]
 pd.to _numeric(col, errors="corce").dropna ()를 반환합니다
 pd.to _numeric(PD)를 반환합니다.시리즈(원시, 오류="강제")드롭나 ()


def get_usd_krw_rate (기본값: float = 1400.0) -> float:
 시도:
 fx = yf.download("KRW=X", period="5d", interval="1d", 자동 조정=사실, 진행 상황=false)
 s = _extract_close_시리즈(fx)
 len(s) > 0이고 float(s.iloc[-1]) > 0인 경우:
 반환 플로트(s.iloc[-1])
 예외:
 통과하다
 기본값_rate 반환


def 형식_krw(금액: 플로트) -> str:
 금액이 없음 또는 np.isan(금액) 또는 np.isinf(금액)인 경우:
 돌아가다 "-"
 abs(금액) >= 100_000_000인 경우:
 반환 f"₩{금액 / 100_000_000:.2f}억"
 abs(금액) >= 10_000인 경우:
 반환 f"₩{금액:.0f}"
 반환 f"₩{금액:.1f}"


def resolve_ticker(query: str):
    q = str(query or "").strip()
    if not q:
        return None

 kr_map = {
 "삼성전자": "005930.KS",
 "SK하이닉스": "000660.KS",
 "LG에너지솔루션": "373220.KS",
 "삼성바이오로직스": "207940.KS",
 "현대차": "005380.KS",
 "기아": "000270.KS",
 "NAVER": "035420.KS",
 "네이버": "035420.KS",
 "카카오": "035720.KS",
 "LG전자": "066570.KS",
    }
 us_map = {
 "nvidia": "NVDA",
 "엔비디아": "NVDA",
 "apple": "AAPL",
        "애플": "AAPL",
        "tesla": "TSLA",
        "테슬라": "TSLA",
        "microsoft": "MSFT",
        "마이크로소프트": "MSFT",
        "amazon": "AMZN",
        "아마존": "AMZN",
        "google": "GOOGL",
        "alphabet": "GOOGL",
        "알파벳": "GOOGL",
        "알파벳a": "A",
        "알파벳b": "B",
        "구글": "GOOGL",
        "meta": "META",
        "메타": "META",
        "amd": "AMD",
        "palantir": "PLTR",
        "sandisk": "SNDK",
        "샌디스크": "SNDK",
        "voo": "VOO",
        "ivv": "IVV",
        "qqq": "QQQ",
    }

    if q in kr_map:
        return ("KR", kr_map[q])
    if q.upper().endswith(".KS") or q.upper().endswith(".KQ"):
        return ("KR", q.upper())
    if q.isdigit() and len(q) == 6:
        for sfx in (".KS", ".KQ"):
            try:
                test = yf.download(f"{q}{sfx}", period="5d", interval="1d", auto_adjust=True, progress=False)
                if len(_extract_close_series(test)) > 0:
                    return ("KR", f"{q}{sfx}")
            except Exception:
                continue

    low = q.lower()
    if low in us_map:
        return ("US", us_map[low])

    try:
        search = yf.Search(q, max_results=6)
        quotes = getattr(search, "quotes", None)
        if isinstance(quotes, list):
            for item in quotes:
                if not isinstance(item, dict):
                    continue
                sym = str(item.get("symbol") or "").strip().upper()
                if sym.endswith(".KS") or sym.endswith(".KQ"):
                    return ("KR", sym)
            us_exch = {"NMS", "NGM", "NCM", "NYQ", "ASE", "PCX", "NASDAQ", "NYSE"}
            for item in quotes:
                if not isinstance(item, dict):
                    continue
                sym = str(item.get("symbol") or "").strip().upper()
                exch = str(item.get("exchange") or "").strip().upper()
                qtype = str(item.get("quoteType") or "").strip().upper()
                if sym and "." not in sym and (exch in us_exch or qtype == "EQUITY"):
                    return ("US", sym)
    except Exception:
        pass

    cleaned = q.upper()
    if re.fullmatch(r"[A-Z0-9.\-]{1,10}", cleaned):
        return ("US", cleaned)
    return None


def get_stock_log_path(log_dir: str, ticker: str) -> str:
    os.makedirs(log_dir, exist_ok=True)
    safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", ticker).strip("_")
    return os.path.join(log_dir, f"{safe_name}_range_log.csv")


def get_bias_icon(low_pct: float, high_pct: float) -> str:
    if abs(high_pct) > abs(low_pct):
        return "🔴"
    if abs(low_pct) > abs(high_pct):
        return "🟢"
    return "⚪"


def update_single_stock_log(log_path: str, ticker: str, closes_series: pd.Series):
    cols = [
        "ticker", "forecast_from_date", "base_close", "base_close_krw",
        "mean_1d", "std_1d", "used_k",
        "d1_low_pct", "d1_high_pct", "d1_low_krw", "d1_high_krw", "d1_badge",
        "d2_low_krw", "d2_high_krw",
        "actual_1d_date", "actual_1d_close", "actual_1d_pct",
        "in_range_1d", "abs_err_pct"
    ]
    if os.path.exists(log_path):
        try:
            log_df = pd.read_csv(log_path)
        except Exception:
            log_df = pd.DataFrame(columns=cols)
    else:
        log_df = pd.DataFrame(columns=cols)

    dates_str = [pd.Timestamp(d).strftime("%Y-%m-%d") for d in closes_series.index]
    close_map = dict(zip(dates_str, [float(v) for v in closes_series.values]))

    for idx, row in log_df.iterrows():
        if pd.isna(row.get("actual_1d_pct")):
            f_date = str(row.get("forecast_from_date", ""))
            if f_date in close_map:
                later_dates = [d for d in dates_str if d > f_date]
                if later_dates:
                    next_d = later_dates[0]
                    prev_px = float(row["base_close"])
                    next_px = close_map[next_d]
                    if prev_px > 0:
                        act_pct = (next_px - prev_px) / prev_px * 100.0
                        in_rng = (float(row["d1_low_pct"]) <= act_pct <= float(row["d1_high_pct"]))
                        err_pct = abs(act_pct - float(row["mean_1d"]))
                        log_df.at[idx, "actual_1d_date"] = next_d
                        log_df.at[idx, "actual_1d_close"] = next_px
                        log_df.at[idx, "actual_1d_pct"] = round(act_pct, 4)
                        log_df.at[idx, "in_range_1d"] = bool(in_rng)
                        log_df.at[idx, "abs_err_pct"] = round(err_pct, 4)

    verified = log_df[log_df["actual_1d_pct"].notna()] if not log_df.empty else pd.DataFrame()
    adj_k = 1.0
    if len(verified) >= 10:
        hit_rate = float(verified["in_range_1d"].astype(bool).mean())
        diff_hit = 0.682 - hit_rate
        mean_err = float(verified["abs_err_pct"].mean()) if "abs_err_pct" in verified.columns else np.nan
        mean_std = float(verified["std_1d"].mean()) if "std_1d" in verified.columns else np.nan
        err_adjust = 0.0
        if not np.isnan(mean_err) and not np.isnan(mean_std) and mean_std > 0:
            err_adjust = float(np.clip(((mean_err / mean_std) - 0.85) * 0.25, -0.15, 0.15))
 adj_k = 플로트(np.clip(1.0 + diff_hit * 0.5 + err_adjust, 0.75, 1.50))

 adj_k, log_df 반환


def process_one_stock_safely(query: str, usd_krw: float, log_dir: str = LOG_DIR) -> dict:
 시도:
 해결됨 = resolve_ticker(query)
 해결되지 않은 경우:
 돌아가다 {
 "입력": query, "티커": "-", "상태": "❌ 매핑실패", "기준일": "-",
 "기준가(원)": "-", "1일예상": "-", "1일예상(원)": "-",
 "2일예상": "-", "2일예상(원)": "-", "신호(1일/2일)": "-"
            }

 마켓, 티커 = 해결됨
 log_path = get_stock_log_path(log_dir, 티커)

 원시 = yf.download(tick, 주기="3mo", 간격="1d", 자동 조정)=사실, 진행 상황=false)
 = _extract_close_series(원시)를 닫습니다
 렌(closes) < 5인 경우:
            돌아가다 {
 "입력": query, "티커": ticker, "상태": "❌ 데이터부족", "기준일": "-",
 "기준가(원)": "-", "1일예상": "-", "1일예상(원)": "-",
 "2일예상": "-", "2일예상(원)": "-", "신호(1일/2일)": "-"
            }

 df = pd.DataFrame({"닫기": 닫기})
 df["chg_pct"] = df["close"].pct_변경 () * 100.0
 df_20d = df.tail(20).copy()

 유효_pct = df_20d["chg_pct"]드롭나 ()
 평균_1d = float(valid_pct.mean()), 만약 len(valid_pct) > 0, 그렇지 않으면 0.0
 len(valid_pct) > 1개의 다른 0.0인 경우 std_1d = float(valid_pct.std ())
 if np.isnan(std_1d):
 std_1d = 0.0

 최신_px =float(df_20d["닫힘").iloc[-1])
 last_date = pd.타임스탬프(df_20d.index[-1]).strftime("%Y-%m-%d")

 adj_k, log_df = update_single_stock_log(log_path, 티커, 닫기)
 eff_std_1d = std_1d * adj_k

 d1_low_pct = mean_1d - eff_std_1d
 d1_high_pct = mean_1d + eff_std_1d

 d2_mean_pct = mean_1d * 2.0
 d2_std_pct = eff_std_1d * np.sqrt(2.0)
 d2_low_pct = d2_mean_pct - d2_std_pct
 d2_high_pct = d2_mean_pct + d2_std_pct

 fx_mult = 1.0(시장 == "KR"이 아닌 경우 usd_kr)
 기본_krw = 최신_px * fx_mult
 d1_low_krw = base_krw * (1.0 + d1_low_pct / 100.0)
 d1_high_krw = 기본_krw * (1.0 + d1_high_pct / 100.0)
 d2_low_krw = base_krw * (1.0 + d2_low_pct / 100.0)
 d2_high_krw = 기본_krw * (1.0 + d2_high_pct / 100.0)

 i1 = get_bias_icon(d1_low_pct, d1_high_pct)
 i2 = get_bias_icon(d2_low_pct, d2_high_pct)

 log_df.empty와 log_df.columns에서 "forecast_from_date"가 아닌 경우:
 log_df = log_df[log_df["forecast_from_date"].astype(str)!= last_date]

 new_row = {
 "tick": 티커,
 "forecast_from_date": 마지막_date,
 "base_close": 라운드(latest_px, 4),
 "base_close_krw": 라운드(base_krw, 1),
            "mean_1d": round(mean_1d, 4),
            "std_1d": round(std_1d, 4),
            "used_k": round(adj_k, 3),
            "d1_low_pct": round(d1_low_pct, 2),
            "d1_high_pct": round(d1_high_pct, 2),
            "d1_low_krw": round(d1_low_krw, 1),
            "d1_high_krw": round(d1_high_krw, 1),
            "d1_badge": f"{i1} {'상승폭' if i1 == '🔴' else '하락폭' if i1 == '🟢' else '동일'}",
            "d2_low_krw": round(d2_low_krw, 1),
            "d2_high_krw": round(d2_high_krw, 1),
            "actual_1d_date": np.nan,
            "actual_1d_close": np.nan,
            "actual_1d_pct": np.nan,
            "in_range_1d": np.nan,
            "abs_err_pct": np.nan,
        }
        log_df = pd.concat([log_df, pd.DataFrame([new_row])], ignore_index=True)
        log_df.to_csv(log_path, index=False)

        return {
            "입력": query,
            "티커": ticker,
            "상태": "✅ 완료",
            "기준일": last_date,
            "기준가(원)": format_krw(base_krw),
            "1일예상": f"{d1_low_pct:+.1f}%~{d1_high_pct:+.1f}%",
            "1일예상(원)": f"{format_krw(d1_low_krw)}~{format_krw(d1_high_krw)}",
            "2일예상": f"{d2_low_pct:+.1f}%~{d2_high_pct:+.1f}%",
            "2일예상(원)": f"{format_krw(d2_low_krw)}~{format_krw(d2_high_krw)}",
            "신호(1일/2일)": f"{i1} / {i2}",
        }
 예외: e:
 인쇄(f"\n[DEBUG {query}] {type(e)}.__name__: {e}"
 인쇄(trace백).format_exc ())
        돌아가다 {
 "입력": query, "티커": "-", "상태": f"⚠️ 에러({type(e).__name__})", "기준일": "-",
 "기준가(원)": "-", "1일예상": "-", "1일예상(원)": "-",
 "2일예상": "-", "2일예상(원)": "-", "신호(1일/2일)": "-"
        }


defprint_cumulative_summary(log_dir: str = LOG_DIR):
 패턴 = os.path.join(log_dir, "*_range_log.csv")
 파일 = 정렬됨(glob.glob(pattern))

 인쇄 ("\n" + "=" * 78)
    인쇄("📊 누적 로그 성적 요약 (전체 종목)")
 인쇄 ("=" * 78)
 파일이 아닌 경우:
        인쇄("누적된 로그 파일이 아직 없습니다.")
 인쇄 ("=" * 78)
 돌아가다

 행 = []
 파일 경로:
 시도:
 df = pd.read_csv(경로)
 df.가 비어 있는 경우:
 계속하다.
 티커 = str(df["tick").dropna ()iloc[-1]에서 df["ticker"]가 아닌 경우 df["ticker").dropna ()emptelse os.path.basename (경로)
 확인됨 = df["actual_1d_pct"].notna ()] 만약 df.columns에서 "actual_1d_pct"라면 pd.데이터프레임()
 v_cnt = len(verified)
 v_cnt > 0인 경우:
 hit_str = f"{float(verified['in_range_1d')].A형(bool.mean()) * 100.0:.1f}%"
 err_str = f"{float(verified['abs_err_pct').mean():.2f}%p"
 그렇지 않으면:
 hit_str = "-"
 err_str = "-"
 k_val = float(df["used_k"].dropna ().iloc[-1])이 df["used_k"]가 아닌 경우 df["used_k"].dropna ().가 비어 있으면 다른 1.0이 됩니다
 base_krw_str = "-"
 df["base_close_krw"]에서 df["base_close_krw"]가 아닌 "base_close_krw"인 경우.dropna ().는 비어 있습니다:
 base_krwhr_str = format_krwhr(float(df["base_close_krwhr").dropna ().iloc[-1])
 행.append({
 "종목": 티커,
 "기록수": 렌(df),
 "검증수": v_cnt,
 "누적적중률": hit_str,
 "평균오차": err_str,
 "배수(k)": f"{k_val:.2f}x",
 "최근기준가(원)": base_krw_str,
 })
 예외: e:
 행.append({
 "종목": os.path.basename(경로),
 "기록수": "-",
 "검증수": "-",
 "누적적중률": f"읽기에러({type(e).__name_})",
 "평균오차": "-",
 "배수(k)": "-",
 "최근기준가(원)": "-",
 })

 행이 있는 경우:
 인쇄(PD).데이터프레임(행).to_string(index=false)
 인쇄 ("=" * 78)


USD_krw_rate = get_usd_krw_rate ()
인쇄(f"💱 적용 환율 (USD/KRW): {USD_krw_rate:.2f}원")

run_rows = [STOCK_LIST 항목에 대한 프로세스_one_stock_safely(항목, USD_krw_rate, LOG_DIR)]
인쇄 ("=" * 78)
인쇄("📌 오늘 배치 실행 요약")
인쇄 ("=" * 78)
인쇄(PD).데이터프레임(run_rows).to_string(index=false)
인쇄 ("=" * 78)

인쇄_cum_summary(LOG_DIR)
