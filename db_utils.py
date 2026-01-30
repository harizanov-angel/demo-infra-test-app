import os
import json
import logging
import psycopg2
import boto3
from botocore.exceptions import ClientError

logging.basicConfig(level=logging.INFO, format='[db_utils] %(message)s')

def get_db_host():
    ssm_param = os.getenv('DB_HOST_PARAMETER')
    region_name = os.getenv('AWS_REGION', 'eu-central-1')
    if ssm_param:
        try:
            ssm = boto3.client('ssm', region_name=region_name)
            response = ssm.get_parameter(Name=ssm_param)
            return response['Parameter']['Value']
        except Exception as e:
            logging.error(f"Error retrieving DB host from SSM: {e}")
            return None
    return os.getenv('DB_HOST')

def get_secret():
    secret_name = os.getenv('DB_CREDENTIALS')
    region_name = os.getenv('AWS_REGION', 'eu-central-1')
    if not secret_name:
        return {
            'username': os.getenv('DB_USER'),
            'password': os.getenv('DB_PASSWORD')
        }
    try:
        client = boto3.client('secretsmanager', region_name=region_name)
        response = client.get_secret_value(SecretId=secret_name)
        secret = json.loads(response['SecretString'])
        return {
            'username': secret['username'],
            'password': secret['password']
        }
    except ClientError as e:
        logging.error(f"Error retrieving secret: {e}")
        return None
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        return None

def get_db_connection():
    creds = get_secret()
    if not creds:
        logging.error("Failed to retrieve database credentials")
        return None
    host = get_db_host()
    if not host:
        logging.error("Failed to retrieve database host")
        return None
    try:
        conn = psycopg2.connect(
            host=host,
            database=os.getenv('DB_NAME'),
            user=creds['username'],
            password=creds['password'],
            port=5432
        )
        return conn
    except Exception as e:
        logging.error(f"Database connection error: {e}")
        return None
