import requests
import json
import jsonpath

url = "https://reqres.in/api/users/2"

file = open('C:\\Users\\saidh\\OneDrive\\Documents\\api_testing\\CreateUser.json', 'r')
json_input = file.read()
request_json = json.loads(json_input)

response = requests.put(url,request_json)
print(response.headers)
