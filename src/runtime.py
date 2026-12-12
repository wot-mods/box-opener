import BigWorld
from adisp import adisp_process
from helpers import dependency, getShortClientVersion
from skeletons.gui.game_control import ILootBoxSystemController
from skeletons.gui.impl import IGuiLoader

__version__ = '@MOD_VERSION@'
WG_CLIENT_SERIES = '@WG_CLIENT_SERIES@'
_PREFIX = '[box-opener]'


def _supported_client(version):
    pattern = r'^(?:v\.)?%s(?:\.\d+)?$' % re.escape(WG_CLIENT_SERIES)
    return bool(version and re.match(pattern, version.strip()))


_log_cfg = {'logLevel': 'error'}


def _info(msg):
    if _log_cfg['logLevel'] == 'info':
        print('%s[info] %s' % (_PREFIX, msg))


def _warn(error):
    print('%s[error] %r' % (_PREFIX, error))
