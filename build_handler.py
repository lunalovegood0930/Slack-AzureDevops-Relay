import os
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

# ユーティリティモジュールから必要な関数をインポート
from utils import extract_base_url, shorten_git_hash, format_elapsed_time
from slack_builder import create_build_complete_message

def handle_build_complete(request_json: dict):
    """
    Azure DevOpsの 'build.complete' イベントを処理し、Slackに通知します。
    """
    
    try:
        # --- 1. データの抽出と整形 ---
        resource_json = request_json["resource"]

        # ビルド情報
        pipeline_name = resource_json["definition"]["name"]
        build_result = resource_json["result"]
        build_number = resource_json["buildNumber"]

        # ビルドターゲット情報
        repository_name = resource_json["repository"]["name"]
        branch_name = resource_json["sourceBranch"]
        # 長いハッシュを短縮 (utils.pyを使用)
        version_number = shorten_git_hash(resource_json["sourceVersion"]) 

        # ビルド日時
        start_time = resource_json["startTime"]
        finish_time = resource_json["finishTime"]
        # 経過時間を算出 (utils.pyを使用)
        elapsed = format_elapsed_time(start_time, finish_time)

        # URL情報
        base_url = extract_base_url(resource_json["url"])
        project_name = resource_json["definition"]["project"]["name"]
        
        # Azure DevOps のURL構造を構築
        project_prefix = f"{base_url}{project_name}/_build"
        
        # ビルド結果メイン画面 URL
        main_url = f"{project_prefix}/results?buildId={resource_json['id']}&view=results"
        # 変更情報画面 URL (下記で動かなんかったら f"{project_url}_traceability/runview/changes?currentRunId={request_json["id"]}" にする)
        change_url = f"{project_prefix}/results?buildId={resource_json['id']}&view=details"
        # ログ画面 URL
        log_url = f"{project_prefix}/results?buildId={resource_json['id']}&view=logs"

        # 暫定値 (実際はコミット情報APIを叩いて取得する必要があります)
        commits_summary = "- 最終コミットメッセージをここに表示 (API取得要)\n- 別のコミット..." 
        platform_name = "Win64" # 固定値は適宜変更してください

        # --- 2. Slackメッセージペイロードの作成 ---
        slack_payload = create_build_complete_message(
            pipeline_name=pipeline_name,
            build_result=build_result,
            build_number=build_number,
            main_url=main_url,
            platform_name=platform_name,
            change_url=change_url,
            repository_name=repository_name,
            branch_name=branch_name,
            version_number=version_number,
            start_time=start_time,
            elapsed=elapsed,
            commits=commits_summary,
            log_url=log_url
        )

        # --- 3. Slackへの送信 ---
        slack_token = os.getenv("SLACK_API_BOT_TOKEN")
        slack_channel = os.getenv("SLACK_CHANNEL")
        client = WebClient(token=slack_token)

        response = client.chat_postMessage(channel=slack_channel, username="Azure Pipelines", icon_url="https://avatars.slack-edge.com/2019-01-17/528389819366_e7a0672f0480b3e98d21_64.png", **slack_payload)
        
        print(f"メッセージを正常に送信しました。TS: {response['ts']}")

    except KeyError as e:
        print(f"Error: Azure DevOpsペイロードに必要なキーがありません: {e}")
    except SlackApiError as e:
        print(f"Error posting message to Slack: {e.response['error']}")
    except Exception as e:
        print(f"予期せぬエラーが発生しました: {e}")