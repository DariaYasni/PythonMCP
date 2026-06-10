import time
import jwt
import json

class BookerClient:
    def __init__(self, request_context=None):
        self.request = request_context
        self.booker_url = "https://restful-booker.herokuapp.com"
        self.ghost_url = "https://daria.ghost.io"
        self.ghost_admin_key = "6a079179327d2b00018ba8a0:6b6399d34320069678f69758a096bba342e1b20bd4d9be276f7b9525cc334057"

    def _get_ghost_headers(self):
        if not self.ghost_admin_key or ":" not in self.ghost_admin_key:
            return {"Content-Type": "application/json"}
            
        key_id, secret = self.ghost_admin_key.split(':')
        iat = int(time.time()) - 30
        exp = iat + 5 * 60  
        header = {'alg': 'HS256', 'kid': key_id}
        payload = {
            'iat': iat,
            'exp': exp,
            'aud': '/v5/admin/'
        }
        token = jwt.encode(payload, bytes.fromhex(secret), algorithm='HS256', headers=header)
        return {
            "Content-Type": "application/json",
            "Authorization": f"Ghost {token}",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

    def get(self, url_or_endpoint, **kwargs):
        if not self.request:
            raise RuntimeError("Playwright request_context не передан in BookerClient!")
        if url_or_endpoint.startswith("http"):
            full_url = url_or_endpoint
        else:
            endpoint = url_or_endpoint.lstrip('/')
            full_url = f"{self.booker_url}/{endpoint}"
        return self.request.get(full_url, **kwargs)

    def post(self, url_or_endpoint, **kwargs):
        if not self.request:
            raise RuntimeError("Playwright request_context не передан in BookerClient!")
        if url_or_endpoint.startswith("http"):
            full_url = url_or_endpoint
        else:
            endpoint = url_or_endpoint.lstrip('/')
            full_url = f"{self.booker_url}/{endpoint}"
        return self.request.post(full_url, **kwargs)

    def create_token(self, username="admin", password="password123"):
        payload = {
            "username": username,
            "password": password
        }
        return self.post("/auth", data=payload)

    def create_post(self, payload):
        url = f"{self.ghost_url}/ghost/api/v5/admin/posts/"
        headers = self._get_ghost_headers()
        
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except json.JSONDecodeError:
                pass

        if isinstance(payload, dict) and "posts" not in payload:
            formatted_payload = {"posts": [payload]}
        else:
            formatted_payload = payload
            
        json_string = json.dumps(formatted_payload)
        return self.post(url, data=json_string, headers=headers)

    def delete_post(self, post_id):
        url = f"{self.ghost_url}/ghost/api/v5/admin/posts/{post_id}/"
        headers = self._get_ghost_headers()
        if self.request:
            return self.request.delete(url, headers=headers)
        raise RuntimeError("Playwright request_context не передан in BookerClient!")

    def get_booking(self, booking_id):
        return self.get(f"/booking/{booking_id}")

    def create_booking(self, booking_data):
        return self.post("/booking", data=booking_data)
    
    def delete_booking(self, booking_id, headers=None):
        if not self.request:
            raise RuntimeError("Playwright request_context не передан in BookerClient!")
        if isinstance(headers, str):
            headers = {"Cookie": f"token={headers}"}
        elif headers is None:
            headers = {"Authorization": "Basic YWRtaW46cGFzc3dvcmQxMjM="}
        return self.request.delete(f"{self.booker_url}/booking/{booking_id}", headers=headers)

