"""Optional AWS integration. Configure environment variables and EC2 IAM role before enabling."""
import os, json
def _client(service):
    import boto3
    return boto3.client(service, region_name=os.getenv("AWS_REGION","ap-south-1"))

def send_to_sqs(payload):
    url=os.getenv("SQS_QUEUE_URL")
    if not url: return "Skipped: SQS_QUEUE_URL is not configured."
    _client("sqs").send_message(QueueUrl=url,MessageBody=json.dumps(payload))
    return "Sent to SQS."

def save_to_dynamodb(item):
    table=os.getenv("DYNAMODB_TABLE")
    if not table: return "Skipped: DYNAMODB_TABLE is not configured."
    _client("dynamodb").put_item(TableName=table,Item={
      "vehicle_id":{"S":str(item["vehicle_id"])},
      "timestamp":{"S":str(item["timestamp"])},
      "overall_health":{"N":str(item["overall_health"])},
      "risk_tier":{"S":str(item["risk_tier"])},
      "issues":{"S":str(item["issues"])}
    })
    return "Saved to DynamoDB."

def publish_alert(vehicle_id, message):
    arn=os.getenv("SNS_TOPIC_ARN")
    if not arn: return "Skipped: SNS_TOPIC_ARN is not configured."
    _client("sns").publish(TopicArn=arn,Subject=f"Fleet maintenance alert: {vehicle_id}",Message=message)
    return "SNS alert published."
