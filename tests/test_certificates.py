"""Certificate checks against a fake HTTPS server on this machine. Needs Python 2.7 and the openssl command."""
import BaseHTTPServer
import json
import os
import shutil
import ssl
import subprocess
import tempfile
import threading
import unittest

from qencode.client import QencodeApiClient

OPENSSL_CONFIG = """
[req]
distinguished_name=dn
x509_extensions=ext
prompt=no
[dn]
CN=localhost
[ext]
subjectAltName=DNS:localhost
basicConstraints=critical,CA:TRUE
"""


class FakeApi(BaseHTTPServer.BaseHTTPRequestHandler):
    def do_POST(self):
        self.server.bodies.append(self.rfile.read(int(self.headers['Content-Length'])))
        body = json.dumps(dict(error=0, token='test-access-token', expire='2030-01-01'))
        self.send_response(200)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class Server(BaseHTTPServer.HTTPServer):
    def handle_error(self, request, client_address):
        pass  # a client that refuses the certificate closes the connection


def start_server(pem=None):
    server = Server(('127.0.0.1', 0), FakeApi)
    server.bodies = []
    if pem:
        server.socket = ssl.wrap_socket(server.socket, certfile=pem, server_side=True)
    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()
    return server


class TestCertificates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # A self-signed certificate for "localhost" only, so 127.0.0.1 is a wrong host name
        cls.dir = tempfile.mkdtemp()
        cls.ca = os.path.join(cls.dir, 'ca.pem')
        config, key, pem = [os.path.join(cls.dir, name) for name in ('openssl.cnf', 'key.pem', 'server.pem')]
        with open(config, 'w') as f:
            f.write(OPENSSL_CONFIG)
        with open(os.devnull, 'w') as null:
            subprocess.check_call(
                ['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-sha256', '-days', '2',
                 '-config', config, '-keyout', key, '-out', cls.ca], stderr=null)
        with open(pem, 'w') as f:
            f.write(open(cls.ca).read() + open(key).read())
        cls.http = start_server()
        cls.https = start_server(pem)

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.https.shutdown()
        shutil.rmtree(cls.dir)

    def setUp(self):
        self.https.bodies = []
        os.environ.pop('SSL_CERT_FILE', None)
        self.addCleanup(os.environ.pop, 'SSL_CERT_FILE', None)

    def client(self, server, scheme='https', host='localhost'):
        return QencodeApiClient('fake-key-for-tests', api_url='%s://%s:%s/' % (scheme, host, server.server_port))

    def assertRefused(self, client, message):
        self.assertTrue(client.error)
        self.assertIsNone(client.access_token)
        self.assertIn(message, client.message)
        self.assertEqual([], self.https.bodies)  # the key was not sent

    def test_self_signed_certificate_is_refused(self):
        self.assertRefused(self.client(self.https), 'certificate verify failed')

    def test_same_certificate_is_accepted_with_its_ca_file(self):
        os.environ['SSL_CERT_FILE'] = self.ca
        client = self.client(self.https)
        self.assertIsNone(client.error, client.message)
        self.assertEqual('test-access-token', client.access_token)

    def test_wrong_host_name_is_refused_even_with_the_ca_file(self):
        os.environ['SSL_CERT_FILE'] = self.ca
        self.assertRefused(self.client(self.https, host='127.0.0.1'), '127.0.0.1')

    def test_plain_http_works(self):
        client = self.client(self.http, scheme='http')
        self.assertIsNone(client.error, client.message)
        self.assertEqual('test-access-token', client.access_token)


if __name__ == '__main__':
    unittest.main()
