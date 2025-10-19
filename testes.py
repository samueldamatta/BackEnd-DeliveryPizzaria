import requests

headers = {
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIyIiwiZXhwIjoxNzYwNTU0NjQzfQ.exu-Wpfis1c0rS2u2nwZkromvhveuqlO9YR-Fn87sCs",
    "Content-Type": "application/json"
}

requisicao = requests.get("http://localhost:8000/auth/refresh", headers=headers)

print(requisicao)
print(requisicao.json())