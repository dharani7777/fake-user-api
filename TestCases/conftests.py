import pytest

def create_user_payload():
    return{
        "name" : "sai",
        "job" : "student"
    }
def BASE_URL():
    return "https://reqres.in/api"