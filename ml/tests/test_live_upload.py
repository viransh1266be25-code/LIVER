import urllib.request
import urllib.error

url = 'http://localhost:8000/api/v1/reports/extract'
boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'

# 1. Test uploading non-lab image
header = (
    f'--{boundary}\r\n'
    'Content-Disposition: form-data; name="file"; filename="random_photo.png"\r\n'
    'Content-Type: image/png\r\n\r\n'
).encode('utf-8')

with open(r'C:\Users\Asus\.gemini\antigravity\brain\be58da00-0057-444b-9bdc-9140f3af0345\.user_uploaded\media_1790513086469.png', 'rb') as f:
    img_bytes = f.read()

body = header + img_bytes + f'\r\n--{boundary}--\r\n'.encode('utf-8')

req = urllib.request.Request(
    url,
    data=body,
    headers={'Content-Type': f'multipart/form-data; boundary={boundary}'},
    method='POST'
)

print('--- Test 1: Uploading non-lab screenshot ---')
try:
    with urllib.request.urlopen(req) as resp:
        print('Status:', resp.status)
        print('Body:', resp.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print('Rejected as expected! HTTP Status:', e.code)
    print('Server Error Message:', e.read().decode('utf-8'))

# 2. Test uploading authentic LFT report
print('\n--- Test 2: Uploading authentic LFT report ---')
sample_lft = (
    b'METROPOLIS HEALTHCARE LAB REPORT\r\n'
    b'LIVER FUNCTION TEST (LFT)\r\n'
    b'Bilirubin Total: 1.4 mg/dL\r\n'
    b'Bilirubin Direct: 0.35 mg/dL\r\n'
    b'SGPT / ALT: 58.0 U/L\r\n'
    b'SGOT / AST: 46.0 U/L\r\n'
    b'Alkaline Phosphatase: 195.0 U/L\r\n'
    b'Total Protein: 7.0 g/dL\r\n'
    b'Albumin: 3.8 g/dL\r\n'
    b'A:G Ratio: 1.18\r\n'
)

header2 = (
    f'--{boundary}\r\n'
    'Content-Disposition: form-data; name="file"; filename="real_lft.txt"\r\n'
    'Content-Type: text/plain\r\n\r\n'
).encode('utf-8')

body2 = header2 + sample_lft + f'\r\n--{boundary}--\r\n'.encode('utf-8')
req2 = urllib.request.Request(
    url,
    data=body2,
    headers={'Content-Type': f'multipart/form-data; boundary={boundary}'},
    method='POST'
)

try:
    with urllib.request.urlopen(req2) as resp2:
        print('Accepted! HTTP Status:', resp2.status)
        print('Server Response:', resp2.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print('Failed:', e.code, e.read().decode('utf-8'))
