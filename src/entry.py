_controller = Controller()


def init():
    if _controller.patches:
        return
    try:
        version = getShortClientVersion()
        if not _supported_client(version):
            _warn('Unsupported client %s' % version)
            return
        cfg = load_config()
        _log_cfg['logLevel'] = cfg['logLevel']
        _controller.subscribe(cfg)
    except Exception as exc:
        _controller.close()
        _warn(exc)


def fini():
    _controller.close()
