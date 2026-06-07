def classFactory(iface):
    from .dem_profile_plugin import DemProfilePlugin
    return DemProfilePlugin(iface)
