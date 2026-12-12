# -*- coding: utf-8 -*-
DEFAULT_JSON = b'{"pauseSeconds": 1.2, "logLevel": "error"}'
import json
import os
import re


def _parse_config(raw):
    if isinstance(raw, bytes):
        raw = raw.decode('utf-8-sig')
    # Match quoted strings first so an embedded // or escaped quote survives.
    raw = re.sub(r'"(?:[^"\\]|\\.)*"|//[^\r\n]*',
                 lambda m: '' if m.group().startswith('//') else m.group(), raw)
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError('expected a JSON object')
    return data


def _validate_config(data):
    # build.py execs this function in isolation via AST: it may use only builtins, json and re.
    pause = data['pauseSeconds']
    if type(pause) not in (int, float) or not 0.5 <= pause <= 10:
        raise ValueError('pauseSeconds')
    if data['logLevel'] not in ('error', 'info'):
        raise ValueError('logLevel')
    return data


def _config_path(name):
    root = os.getcwd()
    if os.path.basename(root).lower() in ('win32', 'win64'):
        root = os.path.dirname(root)
    return os.path.join(root, 'mods', 'configs', 'box-opener', name)


def load_config():
    defaults = _validate_config(_parse_config(DEFAULT_JSON))
    try:
        with open(_config_path('box-opener.jsonc'), 'rb') as stream:
            raw = stream.read(65537)
        if len(raw) > 65536:
            raise ValueError('file exceeds 64 KiB')
        overrides = _parse_config(raw)
        data = dict(defaults)
        for key in defaults:
            if key in overrides:
                data[key] = overrides[key]
        return _validate_config(data)
    except (IOError, OSError) as exc:
        if exc.errno != 2:
            _warn('Cannot read local config. Using packaged settings.')
    except (KeyError, ValueError, TypeError, OverflowError, RuntimeError):
        _warn('Invalid local config. Using packaged settings.')
    return defaults
