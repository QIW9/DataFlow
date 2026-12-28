import os
from dataflow.serving import APILLMServing_request


def test_openai_serving():
    if not os.environ.get("DF_API_KEY"):
        raise RuntimeError("请先设置环境变量 DF_API_KEY")

    # Use the client's default endpoint unless a compatible endpoint is specified.
    serving = APILLMServing_request(
        api_url=os.environ.get("DF_API_URL", "https://api.openai.com/v1/chat/completions"),
        model_name=os.environ.get("DF_MODEL_NAME", "gpt-4o"),
    )

    # 多轮对话输入（格式为 list[list[dict]]）
    conversations = [[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Who wrote Hamlet?"},
        {"role": "assistant", "content": "Hamlet was written by William Shakespeare."},
        {"role": "user", "content": "When was it written?"}
    ]]

    # 调用接口
    try:
        responses = serving.generate_from_conversations(conversations)
    finally:
        serving.cleanup()

    # 打印结果
    print("输入对话：")
    for turn in conversations[0]:
        print(f"{turn['role']}: {turn['content']}")
    print("\n模型输出：")
    print(responses[0])

    # 简单检查
    if responses[0] is None:
        raise RuntimeError("请求失败，返回 None")
    # elif "1600" not in responses[0] and "17" not in responses[0]:
    #     raise RuntimeError(f"模型返回可能不包含预期年份信息：{responses[0]}")

    print("✅ 多轮对话 API 调用测试成功")

# 运行测试
if __name__ == "__main__":
    test_openai_serving()
