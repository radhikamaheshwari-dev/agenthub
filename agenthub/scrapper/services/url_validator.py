
import ipaddress
import socket
from urllib.parse import urlparse


def validate_url(url):
    """
    Validate a URL and return its parsed details and approved IP addresses.
    Only public HTTP/HTTPS destinations on standard ports are allowed.
    """
    if not isinstance(url, str) or not url:
        raise ValueError("A URL is required.")

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    if not parsed.hostname:
        raise ValueError("URL must contain a hostname.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not allowed.")

    if parsed.port not in (None, 80, 443):
        raise ValueError("Only standard HTTP and HTTPS ports are allowed.")

    hostname = parsed.hostname
    port = parsed.port or (443 if parsed.scheme == "https" else 80)

    try:
        ip = ipaddress.ip_address(hostname)
        addresses = [ip]
    except ValueError:
        try:
            resolved = socket.getaddrinfo(
                hostname,
                port,
                type=socket.SOCK_STREAM,
            )
        except socket.gaierror as error:
            raise ValueError("Could not resolve URL hostname.") from error

        addresses = list({
            ipaddress.ip_address(item[4][0])
            for item in resolved
        })

    if not addresses:
        raise ValueError("URL hostname did not resolve.")

    for address in addresses:
        if not address.is_global:
            raise ValueError(
                "Private or non-public IP addresses are not allowed."
            )

    return parsed, addresses
