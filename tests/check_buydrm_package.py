"""Checks the installed package: BuyDRM requests can be created. Needs Python 2.7, qencode[buydrm] and openssl.

Run it from another folder, so that the installed package is used and not the source code.
"""
import os
import shutil
import subprocess
import tempfile
import uuid

import qencode
from qencode.drm.buydrm_v4 import create_cpix_user_request

folder = tempfile.mkdtemp()
try:
    key, cert = os.path.join(folder, 'key.pem'), os.path.join(folder, 'cert.pem')
    subprocess.check_call(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                           '-subj', '/CN=test', '-keyout', key, '-out', cert])
    kid = str(uuid.uuid4())
    request = create_cpix_user_request([{'kid': kid, 'track_type': 'HD'}], 'media', 'content', 'cenc',
                                       key, cert, use_playready=True, use_widevine=True)
    assert kid in request and 'SignatureValue' in request
    # With your own certificate file instead of the default one
    own = create_cpix_user_request([{'kid': kid, 'track_type': 'HD'}], 'media', 'content', 'cenc',
                                   key, cert, delivery_public_cert_path=cert, use_widevine=True)
    assert open(cert).read().split('\n')[1] in own
finally:
    shutil.rmtree(folder)
print('BuyDRM request created with the package in ' + os.path.dirname(qencode.__file__))
