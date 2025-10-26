from datetime import datetime
from urllib.parse import urlparse

# 定数として色とデフォルト値を定義
COLOR_MAP = {
    "succeeded": "#2eb67d",  # 緑
    "failed": "#e01e5a"     # 赤
}
DEFAULT_COLOR = "#ecb22e" # 黄色 (進行中や不明の場合)

def get_color_from_result(result: str) -> str:
    """
    ビルド結果の文字列に基づいてSlackの色コードを返します。
    """
    return COLOR_MAP.get(result.lower(), DEFAULT_COLOR)

def extract_base_url(url: str) -> str:
    """
    完全なURLからスキームとネットロケーションのみを抽出してベースURLを返します。
    例: https://dev.azure.com/XeProject/5b86d43b... -> https://dev.azure.com/
    """
    parsed_url = urlparse(url)
    return f"{parsed_url.scheme}://{parsed_url.netloc}/"

def shorten_git_hash(full_hash: str, length: int = 8) -> str:
    """
    Gitのフルコミットハッシュから先頭数文字を抽出して短縮します。(SHA-1)

    Args:
        full_hash: 完全なコミットハッシュ文字列。
        length: 抽出したい先頭の文字数 (デフォルトは8)。
    """
    if not full_hash or len(full_hash) < length:
        return full_hash
    return full_hash[:length]

def parse_iso_time_robust(time_str: str) -> datetime:
    """
    ISO 8601形式の時刻文字列を堅牢にパースします。
    マイクロ秒の桁数補正と'Z' (UTC) の処理を行います。
    """
    # 'Z'を'+00:00'に置換してdatetime.fromisoformatに対応させる
    time_str = time_str.replace('Z', '+00:00')
    
    parts = time_str.split('.')
    if len(parts) > 1:
        datetime_part = parts[0]
        # タイムゾーン情報を含む可能性があるため、最後の6桁をtzとして分離
        microsecond_part_and_tz = parts[1]
        
        # マイクロ秒部分を抽出 (タイムゾーン情報('+00:00'など6文字)を除いた部分)
        microsecond_part = microsecond_part_and_tz[:-6]
        tz_part = microsecond_part_and_tz[-6:]
        
        # マイクロ秒部分を6桁にゼロ埋め
        padded_microsecond = microsecond_part.ljust(6, '0')
        
        return datetime.fromisoformat(f"{datetime_part}.{padded_microsecond}{tz_part}")
    else:
        # マイクロ秒がない場合はそのままパース
        return datetime.fromisoformat(time_str)

def format_elapsed_time(start_time_str: str, finish_time_str: str) -> str:
    """
    ISO 8601形式の開始時刻と終了時刻から経過時間を計算し、
    "Xh Ym Zs" の形式でフォーマットします。
    """
    try:
        start_time = parse_iso_time_robust(start_time_str)
        finish_time = parse_iso_time_robust(finish_time_str)

        elapsed_time = finish_time - start_time
        
    except ValueError as e:
        # パースエラーの場合はエラーメッセージを返す
        return f"Error: {e}"

    total_seconds = int(elapsed_time.total_seconds())

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    
    parts = []
    # 0時間でも、分が表示される場合は時間表示を省略 (例: 0h 3m 16s -> 3m 16s)
    if hours > 0:
        parts.append(f"{hours}h")
    # 分は、時間があるか、分自体が0より大きい場合に表示
    if minutes > 0 or hours > 0: 
        parts.append(f"{minutes}m")
    # 秒は常に表示
    parts.append(f"{seconds}s")
        
    return " ".join(parts)