import requests
import json

url = "https://reqres.in/api/users"
def test_create_new_user():
    file = open('C:\\Users\\saidh\\OneDrive\\Documents\\api_testing\\CreateUser.json', 'r')
    json_input = file.read()
    request_json = json.loads(json_input)

    response = requests.post(url,request_json)
    print(response.headers)
