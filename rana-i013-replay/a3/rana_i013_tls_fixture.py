"""I013-A3 bounded actual TLS exchange with a loopback-only synthetic gateway.

No live endpoint, external DNS, real credential loading or live arming path.
The trusted local fixture provisioner controls CA file and port.
"""
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
import math
import re
import socket
import ssl
import time
from rana_i013_endpoint_contract import (EndpointPlan, EndpointError, FIXTURE_HOST,
    FIXTURE_PATH, HEADER_MAX, MAX_WIRE, encode_fixture_request, decode_fixture_response)

FIXTURE = EndpointPlan("https://"+FIXTURE_HOST+FIXTURE_PATH,"offline-double-v1","fixture-node-512")
MAX_RESPONSE = HEADER_MAX + MAX_WIRE + 4

@dataclass(frozen=True)
class LoopbackTLSFixture:
    port: int
    ca_file: Path
    peer_sha256: str
    fixture_token: str = field(repr=False, compare=False)
    timeout: float = 2.0

    def __post_init__(self):
        if type(self.port) is not int or not 1 <= self.port <= 65535:
            raise EndpointError("FIXTURE_PORT")
        if type(self.peer_sha256) is not str or not re.fullmatch(r"[a-f0-9]{64}",self.peer_sha256):
            raise EndpointError("PEER_PIN")
        if type(self.fixture_token) is not str or not re.fullmatch(r"fixture-[a-f0-9]{32}",self.fixture_token):
            raise EndpointError("FIXTURE_TOKEN_ONLY")
        if type(self.timeout) not in (float,int) or not math.isfinite(self.timeout) or not .05 <= self.timeout <= 10:
            raise EndpointError("FIXTURE_TIMEOUT")

    def exchange(self,wire):
        # Validate all model-facing data before making a connection or adding token.
        request=encode_fixture_request(FIXTURE,wire)
        head,body=request.split(b"\r\n\r\n",1)
        authenticated=head+b"\r\nAuthorization: Bearer "+self.fixture_token.encode("ascii")+b"\r\n\r\n"+body
        deadline=time.monotonic()+self.timeout
        def remaining():
            left=deadline-time.monotonic()
            if left<=0: raise EndpointError("TLS_DEADLINE")
            return left
        try:
            ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.minimum_version=ssl.TLSVersion.TLSv1_2
            ctx.load_verify_locations(cafile=str(self.ca_file))
            # Numeric loopback address, no DNS/proxy/redirects. Name verifies fixture cert.
            with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as plain:
                plain.settimeout(remaining());plain.connect(("127.0.0.1",self.port))
                plain.settimeout(remaining())
                with ctx.wrap_socket(plain,server_hostname=FIXTURE_HOST,suppress_ragged_eofs=False) as tls:
                    if sha256(tls.getpeercert(binary_form=True)).hexdigest()!=self.peer_sha256:
                        raise EndpointError("PEER_PIN_MISMATCH")
                    tls.settimeout(remaining());tls.sendall(authenticated)
                    raw=bytearray()
                    while True:
                        tls.settimeout(remaining());part=tls.recv(min(4096,MAX_RESPONSE+1-len(raw)))
                        if not part: break
                        raw.extend(part)
                        if len(raw)>MAX_RESPONSE: raise EndpointError("TLS_RESPONSE_BOUNDS")
                    remaining()
            return decode_fixture_response(FIXTURE,wire,bytes(raw))
        except EndpointError:
            raise
        except (OSError,ValueError,ssl.SSLError):
            # Never return exception details, headers, raw request or credential.
            raise EndpointError("TLS_EXCHANGE_UNKNOWN") from None
