import urllib.request, json, sys, uuid

BASE = 'http://localhost:8000'

uniq = uuid.uuid4().hex[:8]
TEST_EMAIL = f'qa_{uniq}@test.com'
XSS_EMAIL = f'xss_{uniq}@test.com'
TEST_PW = 'test123456'

def req(method, path, data=None, headers=None):
    url = BASE + path
    hdrs = {'Content-Type': 'application/json'} if data else {}
    if headers:
        hdrs.update(headers)
    body = json.dumps(data).encode() if data else None
    r = urllib.request.Request(url, data=body, headers=hdrs, method=method)
    try:
        resp = urllib.request.urlopen(r)
        return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        try:
            err_body = json.loads(e.read().decode())
        except:
            err_body = e.read().decode()
        return e.code, err_body

ok, fail = 0, 0
def test(name, method, path, data=None, expected_status=None, headers=None):
    global ok, fail
    try:
        status, body = req(method, path, data, headers)
        if expected_status and status != expected_status:
            print(f'FAIL {name}: expected {expected_status}, got {status} - {body}')
            fail += 1
        else:
            print(f'OK   {name}: {status} {body}')
            ok += 1
    except Exception as e:
        print(f'FAIL {name}: exception - {e}')
        fail += 1

# Health
test('Health', 'GET', '/api/health', expected_status=200)

# Register edge cases
test('Register no name', 'POST', '/auth/register', {'email':'a@b.com','password':'123456'}, 400)
test('Register no email', 'POST', '/auth/register', {'name':'A','password':'123456'}, 400)
test('Register short pw', 'POST', '/auth/register', {'name':'A','email':'a@b.com','password':'12345'}, 400)
test('Register invalid email', 'POST', '/auth/register', {'name':'A','email':'not-an-email','password':'123456'}, 400)
test('Register valid', 'POST', '/auth/register', {'name':'QA','email':TEST_EMAIL,'password':TEST_PW}, 200)
test('Register duplicate', 'POST', '/auth/register', {'name':'QA','email':TEST_EMAIL,'password':TEST_PW}, 400)

# Login edge cases
test('Login empty', 'POST', '/auth/login', {}, 400)
test('Login wrong pw', 'POST', '/auth/login', {'email':'75.hachemnajjar@gmail.com','password':'wrong'}, 401)
test('Login non-existent user', 'POST', '/auth/login', {'email':'noone@no.com','password':'test123'}, 401)
# Register a user, login before approval should get 403
test('Login not approved', 'POST', '/auth/login', {'email':TEST_EMAIL,'password':TEST_PW}, 403)

# Forgot password
test('Forgot valid', 'POST', '/auth/forgot-password', {'email':'75.hachemnajjar@gmail.com'}, 200)
test('Forgot unknown', 'POST', '/auth/forgot-password', {'email':'unknown@test.com'}, 200)
test('Forgot no email', 'POST', '/auth/forgot-password', {}, 400)

# Reset password
test('Reset invalid token', 'POST', '/auth/reset-password', {'token':'bad','password':'newpass123'}, 400)
test('Reset short pw', 'POST', '/auth/reset-password', {'token':'bad','password':'ab'}, 400)

# Logout
test('Logout no auth', 'POST', '/auth/logout', {}, 200)

# Admin without auth — should be 401 (not 403)
test('Admin pending no auth', 'GET', '/admin/pending-users', expected_status=401)

# Protected without auth
test('Dashboard no auth', 'GET', '/dashboard', expected_status=401)
test('Parcelles no auth', 'GET', '/parcelles', expected_status=401)
test('Forages no auth', 'GET', '/forages', expected_status=401)

# Test XSS / injection attempts
test('Login XSS attempt', 'POST', '/auth/login', {'email':'<script>alert(1)</script>','password':'test123'}, 401)
test('Register XSS name', 'POST', '/auth/register', {'name':'<script>alert(1)</script>','email':XSS_EMAIL,'password':TEST_PW}, 200)

# Test verbose fields / long strings — should fail email validation
test('Register long email', 'POST', '/auth/register', {'name':'Test','email':'a'*300+'@test.com','password':TEST_PW}, 400)

print(f'\n=== Results: {ok} passed, {fail} failed ===')
sys.exit(0 if fail == 0 else 1)
