
import csv
import io

import http.client
import ssl
from bs4 import BeautifulSoup
from pypdf import PdfReader

from scrapper.services.url_validator import validate_url


class PinnedHTTPSConnection(http.client.HTTPSConnection):
    def __init__(self, ip_address, hostname, port, timeout=15):
        self.original_hostname = hostname

        super().__init__(
            ip_address,
            port=port,
            timeout=timeout,
            context=ssl.create_default_context(),
        )

    def connect(self):
        self.sock = self._create_connection(
            (self.host, self.port),
            self.timeout,
            self.source_address,
        )

        if self._tunnel_host:
            self._tunnel()

        self.sock = self._context.wrap_socket(
            self.sock,
            server_hostname=self.original_hostname,
        )


class ParserService:

    @staticmethod
    def parse(request):
        if request.kind == "url":
            return ParserService._parse_html(request)

        if request.kind == "pdf":
            return ParserService._parse_pdf(request)

        if request.kind == "csv":
            return ParserService._parse_csv(request)

        if request.kind == "text":
            return request.title or "Pasted Text", request.raw_text

        raise ValueError(f"Unsupported request kind: {request.kind}")


    @staticmethod
    def _parse_html(request):
        parsed, addresses = validate_url(request.url)

        hostname = parsed.hostname
        port = parsed.port or (443 if parsed.scheme == "https" else 80)

        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query

        address = next(
            (item for item in addresses if item.version == 4),
            addresses[0],
        )

        if parsed.scheme == "https":
            connection = PinnedHTTPSConnection(
                ip_address=address.compressed,
                hostname=hostname,
                port=port,
                timeout=15,
            )
            
        else:
            connection = http.client.HTTPConnection(
                address.compressed,
                port=port,
                timeout=15,
            )

        try:
            connection.request(
                "GET",
                path,
                headers={
                    "Host": parsed.netloc,
                    "User-Agent": "AgentHub/1.0",
                },
            )

            response = connection.getresponse()

            if 300 <= response.status < 400:
                raise ValueError("Redirects are not allowed.")

            if response.status >= 400:
                raise ValueError(
                    f"Website returned HTTP status {response.status}."
                )

            content = response.read()
            charset = response.headers.get_content_charset() or "utf-8"
            html = content.decode(charset, errors="replace")

        finally:
            connection.close()

        soup = BeautifulSoup(html, "html.parser")

        title = (
            soup.title.get_text(strip=True)
            if soup.title
            else request.title or request.url
        )

        for element in soup.find_all(
            ["nav", "script", "style", "footer"]
        ):
            element.decompose()

        text = soup.get_text("\n", strip=True)

        return title, text


    @staticmethod
    def _parse_pdf(request):
        with request.file.open("rb") as file:
            reader = PdfReader(file)

            metadata_title = (
                reader.metadata.title
                if reader.metadata
                else None
            )

            title = (
                metadata_title
                if metadata_title and metadata_title.lower() != "untitled"
                else request.title or request.file.name
            )

            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        return title, text

    @staticmethod
    def _parse_csv(request):
        with request.file.open("rb") as file:
            text_file = io.TextIOWrapper(
                file,
                encoding="utf-8-sig",
                newline="",
            )

            reader = csv.reader(text_file)
            text = "\n".join(
                ", ".join(row)
                for row in reader
            )

        title = request.title or request.file.name

        return title, text
