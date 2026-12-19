def classFactory(iface):
    from .plugin import LCZPlugin
    return LCZPlugin(iface)
