import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE = 'http://localhost:8000'

def post(path, data, token=None):
    url = BASE + path
    b = json.dumps(data).encode('utf-8')
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    req = Request(url, data=b, headers=headers, method='POST')
    try:
        with urlopen(req) as resp:
            return json.load(resp)
    except HTTPError as e:
        print('HTTPError', e.code, e.reason)
        try:
            print(e.read().decode())
        except:
            pass
        return None
    except URLError as e:
        print('URLError', e.reason)
        return None

# register/login
post('/auth/register', {'username':'EshanChattaraj','email':'eshan@example.com','password':'DemoPass123!','role':'librarian'})
login = post('/auth/login', {'username':'EshanChattaraj','password':'DemoPass123!'})
if not login:
    print('Login failed')
    raise SystemExit(1)
token = login.get('access_token')
print('token length', len(token))

books = [
    {'title':'The Neighborhood Library','isbn':'9781234567897','published_year':2023,'authors':['Eshan Chattaraj'],'categories':['Community','Management']},
    {'title':'Modern Lending Systems','isbn':'9789876543210','published_year':2024,'authors':['Jane Library'],'categories':['Technology','Library']},
    {'title':'Neighborhood Reading Habits','isbn':'9781112223334','published_year':2022,'authors':['Amira Santos'],'categories':['Lifestyle','Education']},
]
created_books = []
for b in books:
    cb = post('/api/v1/books', b, token)
    print('book', cb and cb.get('id'))
    if cb:
        created_books.append(cb)

members = [
    {'full_name':'Eshan Chattaraj','email':'eshan.member@example.com','phone':'0011'},
    {'full_name':'Mia Rivera','email':'mia.rivera@example.com','phone':'0022'},
]
created_members = []
for m in members:
    cm = post('/api/v1/members', m, token)
    print('member', cm and cm.get('id'))
    if cm:
        created_members.append(cm)

if created_books and created_members:
    pb = post('/api/v1/borrowings', {'member_id': created_members[0]['id'], 'book_id': created_books[0]['id']}, token)
    print('borrow', pb and pb.get('id'))

print('Done')
