import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.mail.backends.base import BaseEmailBackend


class ResendEmailBackend(BaseEmailBackend):
    """Envía los correos de recuperación por la API de Resend."""

    def send_messages(self, email_messages):
        enviados = 0
        for mensaje in email_messages:
            if not mensaje.recipients():
                continue
            if not settings.RESEND_API_KEY or settings.DEFAULT_FROM_EMAIL.endswith('.local>'):
                raise ImproperlyConfigured(
                    'Configura RESEND_API_KEY y DEFAULT_FROM_EMAIL en Render.'
                )
            solicitud = Request(
                'https://api.resend.com/emails',
                data=json.dumps({
                    'from': mensaje.from_email,
                    'to': mensaje.to,
                    'subject': mensaje.subject,
                    'text': mensaje.body,
                }).encode('utf-8'),
                headers={
                    'Authorization': f'Bearer {settings.RESEND_API_KEY}',
                    'Content-Type': 'application/json',
                    'User-Agent': 'DomiPedidosX/1.0',
                },
                method='POST',
            )
            try:
                with urlopen(solicitud, timeout=10):
                    enviados += 1
            except HTTPError as error:
                raise RuntimeError(f'Resend rechazó el envío (HTTP {error.code}).') from None
            except (URLError, TimeoutError):
                raise RuntimeError('No se pudo conectar con Resend.') from None
        return enviados
