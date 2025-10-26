import functions_framework
from dotenv import load_dotenv

# --- ハンドラをインポート ---
# 新しい通知タイプを追加する際は、ここにインポート行を追加します
from build_handler import handle_build_complete

# --- イベントとハンドラのマップ ---
# Azure DevOpsのイベント名と、対応する処理関数をマッピングします。
# 新しい通知タイプ (例: "git.pullrequest.created") を追加する際は、ここに追加します。
EVENT_HANDLERS = {
    "build.complete": handle_build_complete,
    # "git.pullrequest.created": handle_pr_created,  # <- 今後追加するイベント
}

@functions_framework.http
def main(request):
    """
      HTTPリクエストを受け取り、Azure DevOpsのイベントタイプに基づいて
      適切なハンドラ関数にルーティングします。
    """

    # 環境変数 (.env) のロード (開発環境用)
    load_dotenv()

    try:
        request_json = request.get_json(silent=True)
        request_args = request.args
    except Exception as e:
        # JSONパースエラー
        print(f"Error parsing JSON: {e}")
        return { 'statusCode': 400, 'body': 'Invalid JSON format' }

    if not request_json or "eventType" not in request_json:
        # イベントタイプがない場合は、ヘルスチェックや無効なリクエストと見なす
        return { 'statusCode': 200, 'body': 'No eventType in payload.' }

    event_type = request_json["eventType"]

    if event_type in EVENT_HANDLERS:
        handler_function = EVENT_HANDLERS[event_type]
        
        print(f"Handling event type: {event_type}")
        
        # 適切なハンドラ関数を実行
        handler_function(request_json)
        
    else:
        print(f"Warning: No handler defined for event type: {event_type}")
        
    return { 'statusCode': 200, 'body': 'OK' }