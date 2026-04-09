import boto3, json
from botocore.config import Config

s3 = boto3.client(
    's3',
    region_name='ap-south-1',
    endpoint_url='https://s3.ap-south-1.amazonaws.com',
    config=Config(signature_version='s3v4')
)
dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
table = dynamodb.Table('files')
BUCKET = 'fileshare-raw-atharva'

def lambda_handler(event, context):
    short_code = event['pathParameters']['shortCode']
    item = table.get_item(Key={'shortCode': short_code}).get('Item')
    
    if not item:
        return {
            'statusCode': 404,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'message': 'Link expired or not found'})
        }
    
    download_url = s3.generate_presigned_url(
        'get_object',
        Params={
            'Bucket': BUCKET,
            'Key': item['s3Key']
        },
        ExpiresIn=300
    )
    
    return {
        'statusCode': 302,
        'headers': {
            'Location': download_url,
            'Access-Control-Allow-Origin': '*',
            'Content-Disposition': 'attachment; filename=' + item['filename']
        },
        'body': ''
    }
