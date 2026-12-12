class Controller(object):
    def __init__(self):
        self.patches = []
        self.lobby_listener = None
        self.banner_shown = False

    def replace(self, owner, name, wrapper):
        original = getattr(owner, name)
        # An unbound method of the client's Python 2 has to go back as the plain function.
        self.patches.append((owner, name, vars(owner)[name]))
        setattr(owner, name, lambda *args, **kwargs: wrapper(original, *args, **kwargs))

    def subscribe(self, cfg):
        from gui.impl.lobby.lootbox_system import states
        from gui.impl.lobby.lootbox_system.base.submodels import home
        from gui.shared import events, g_eventBus

        def open_boxes(original, event_name, category, count, *args, **kwargs):
            # The count alone does not tell "all" from the client's own 5.
            if count > 1 and home.Home._Home__options.get('openingOption') == _ALL:
                _open_all(event_name, category, count, cfg['pauseSeconds'])
            else:
                original(event_name, category, count, *args, **kwargs)

        # Replaced in the module that calls them: the reward views keep their own.
        self.replace(home, 'getOpeningOptions', _opening_options)
        self.replace(home, 'openBoxes', open_boxes)
        self.replace(home.Home, '_Home__updateCounters', _update_counters)
        self.replace(states.LootBoxMainState, 'registerTransitions', _return_to_boxes)
        key = events.GUICommonEvent.LOBBY_VIEW_LOADED
        g_eventBus.addListener(key, self.show_banner)
        self.lobby_listener = (g_eventBus, key)

    def show_banner(self, event):
        if self.banner_shown:
            return
        try:
            from gui import SystemMessages
            message = ('<font size="16" color="#00b034">%s</font>'
                       '<font size="14" color="#F5DEB3"><tab><tab><b> ver. </b></font>'
                       '<font size="16" color="#00F5FF">%s</font>'
                       '<br><font size="15" color="#FFFF00">WG client up to %s</font>'
                       % (u'@MOD_NAME@', __version__, WG_CLIENT_SERIES))
            SystemMessages.pushMessage(message, SystemMessages.SM_TYPE.GameGreeting)
            self.banner_shown = True
            print('[box-opener] greeting delivered: box-opener %s' % __version__)
        except Exception as exc:
            _warn(exc)

    def close(self):
        if self.lobby_listener is not None:
            bus, key = self.lobby_listener
            self.lobby_listener = None
            bus.removeListener(key, self.show_banner)
        while self.patches:
            setattr(*self.patches.pop())
