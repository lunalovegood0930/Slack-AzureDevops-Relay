from utils import get_color_from_result

def create_build_complete_message(
    pipeline_name: str, build_result: str, build_number: str, main_url: str, 
    platform_name: str, change_url: str, repository_name: str, branch_name: str, 
    version_number: str, start_time: str, elapsed: str, commits: str, log_url: str
) -> dict:
    """
    ビルド完了通知用のSlackメッセージペイロード（attachments形式）を構築します。
    """
    color = get_color_from_result(build_result)
    
    # 以前のエラー対策として、トップレベルのtextを必ず含める
    #fallback_text = f"ビルドが完了しました: {pipeline_name} (#{build_number}) - {build_result.upper()}"
    fallback_text = ""

    # Slackの attachments 配列の中身を定義
    attachments_data = [
        {
            "fallback": fallback_text,
            "color": color, # attachmentsのカラーラインを使用
            "blocks": [
                {
                    "type": "divider"
                },
                # 1. パイプライン名、ビルド番号、プラットフォーム、View changeボタン
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*{pipeline_name}* | <{main_url}|{build_number}> | *{platform_name}* ({build_result.capitalize()})"
                    },
                    "accessory": {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "View change",
                        },
                        "value": "view_change_000",
                        "url": change_url,
                        "action_id": "button-view-change"
                    }
                },
                # 2. リポジトリ情報と時間情報 (2列表示)
                {
                    "type": "section",
                    "fields": [
                        {
                            "type": "mrkdwn",
                            "text": f"*リポジトリ / バージョン:*\n:white_small_square:`{repository_name}`\r:white_small_square:`{branch_name}`\r:white_small_square:`{version_number}`"
                        },
                        {
                            "type": "mrkdwn",
                            "text": f"*時刻 / 経過時間:*\n:white_small_square:`{start_time[:16].replace('T', ' ')}`\r:white_small_square:`{elapsed}`"
                        }
                    ]
                },
                # 3. コミットメッセージ (コードブロック)
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*コミットメッセージ:*\n```{commits}```"
                    }
                },
                # 4. ログボタン
                {
                    "type": "actions",
                    "elements": [
                        {
                            "type": "button",
                            "text": {
                                "type": "plain_text",
                                "text": "Open build log",
                            },
                            "value": "open_log_000",
                            "url": log_url,
                            "action_id": "button-open-log"
                        }
                    ]
                }
            ]
        }
    ]
    
    # chat.postMessageに渡す最終的なペイロードを返す
    return {
        "text": fallback_text, # トップレベルのtextは必須
        "attachments": attachments_data
    }