from django.utils.translation import gettext_lazy
from eventyay.base.plugins import PluginConfig

from . import __version__


class PluginApp(PluginConfig):
    default = True
    name = "eventyay_portone"
    verbose_name = "PortOne"

    class EventyayPluginMeta:
        name = gettext_lazy("PortOne")
        author = "Sungjoon Moon"
        description = gettext_lazy("Accept payments via PortOne, a Korean payment gateway aggregator")
        visible = True
        version = __version__
        category = "PAYMENT"

    def ready(self):
        from . import signals  # NOQA
