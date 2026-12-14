import os
import boto3

lambda_client = boto3.client("lambda")
PUBLIC_FUNCTION = os.environ["PUBLIC_FUNCTION_NAME"]


def handler(event, context):
    action = event.get("action")

    if action == "shutdown":
        lambda_client.put_function_concurrency(
            FunctionName=PUBLIC_FUNCTION,
            ReservedConcurrentExecutions=0
        )
        return {"status": "shutdown"}

    if action == "reset":
        lambda_client.delete_function_concurrency(
            FunctionName=PUBLIC_FUNCTION
        )
        return {"status": "reset"}

    raise ValueError("Unsupported action")
