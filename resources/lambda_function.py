import base64
import gzip
import json

print('Loading function')

def lambda_handler(event, context):
    output = []

    for record in event['records']:
        record_id = record['recordId']
        # 1) Base64 decode to get GZIP bytes
        compressed_payload = base64.b64decode(record['data'])
        # 2) Decompress GZIP → raw JSON bytes
        try:
            decompressed_bytes = gzip.decompress(compressed_payload)
        except Exception as e:
            # If it wasn’t actually compressed, just pass through
            decompressed_bytes = compressed_payload

        # 3) Decode UTF-8 to string
        payload_str = decompressed_bytes.decode('utf-8')

        # 4) (Optional) Parse & transform JSON
        # e.g. parsed = json.loads(payload_str)
        #     ...modify parsed...
        #     payload_str = json.dumps(parsed)

        # 5) Re-encode for Firehose
        encoded_output = base64.b64encode(payload_str.encode('utf-8')).decode('utf-8')

        output.append({
            'recordId': record_id,
            'result': 'Ok',
            'data': encoded_output
        })

    print(f"Successfully processed {len(output)} records.")
    return {'records': output}