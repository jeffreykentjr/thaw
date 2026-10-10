"""Bind a recorded run to frozen source and actual artifact bytes.

The consumer rejects a stale loaded runner or source/artifact changes before
reporting a capture success. This is local run evidence, not a CI manifest.
"""
import ast
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tomllib
import types

LOADED_SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

RUNNER_FILES = ('selfplay.py', 'session_video.py', 'cleanup.py', 'native_input.py', 'web_check.py', 'cdp.py', 'presentation_input.py')


class CaptureRecord(dict):
    """Retain the live launcher arguments without adding report fields."""
    def __init__(self, *args, capture_args=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.capture_args = capture_args


def artifact_digest(name, path):
    if name.startswith('presentation/'):
        from tools.viewer import presentation_input
        return presentation_input.artifact_digest(name, path)
    return digest(path)


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()



def check_loaded_callables(module, path):
    """Compare callable code and literal settings with the claimed source.

    A timestamp-based Python bytecode cache can execute old code while a
    load-time file read sees new bytes. Compile without executing the source.
    """
    source = path.read_bytes()
    tree = ast.parse(source)
    compiled = compile(source, str(path.resolve()), 'exec', dont_inherit=True)
    def definitions(nodes, code, owner):
        for node in nodes:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            expected = next(value for value in code.co_consts
                            if isinstance(value, types.CodeType) and value.co_name == node.name)
            actual = getattr(owner, node.name, None)
            if isinstance(node, ast.ClassDef):
                if not isinstance(actual, type):
                    raise RuntimeError(f'Loaded capture callable differs: {path.name}:{node.name}')
                definitions(node.body, expected, actual)
            else:
                function = getattr(actual, '__func__', actual)
                if getattr(function, '__code__', None) != expected:
                    raise RuntimeError(f'Loaded capture callable differs: {path.name}:{node.name}')
                defaults = tuple(ast.literal_eval(value) for value in node.args.defaults)
                keywords = {arg.arg: ast.literal_eval(value)
                            for arg, value in zip(node.args.kwonlyargs, node.args.kw_defaults)
                            if value is not None}
                if ((function.__defaults__ or ()) != defaults
                        or (function.__kwdefaults__ or {}) != keywords):
                    raise RuntimeError(f'Loaded capture defaults differ: {path.name}:{node.name}')
    definitions(tree.body, compiled, module)
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                value = ast.literal_eval(node.value)
            except (ValueError, TypeError):
                continue
            if getattr(module, node.targets[0].id, None) != value:
                raise RuntimeError(f'Loaded capture setting differs: {path.name}:{node.targets[0].id}')


def loaded_helper(root, name):
    """Select and check the actual launcher realm, including script entry."""
    path = root / 'tools/viewer' / name
    module = sys.modules.get('__main__') if name == 'selfplay.py' else None
    if module is None or Path(getattr(module, '__file__', '')).resolve() != path.resolve():
        module = importlib.import_module('tools.viewer.' + Path(name).stem)
    loaded = getattr(module, 'LOADED_RUNNER_SHA256' if name == 'selfplay.py' else 'LOADED_SOURCE_SHA256', None)
    if Path(module.__file__).resolve() != path.resolve() or loaded != digest(path):
        raise RuntimeError(f'Loaded capture helper differs from the frozen source: {name}')
    check_loaded_callables(module, path)
    return module


def loaded_helpers(root):
    """Reject cached helper source and retained imported cleanup aliases."""
    modules = {name: loaded_helper(root, name) for name in (*RUNNER_FILES, 'producer.py')}
    cleanup, recorder = modules['cleanup.py'], modules['session_video.py']
    if modules['selfplay.py'].Teardown is not cleanup.Teardown:
        raise RuntimeError('Loaded launcher cleanup alias differs from the bound helper')
    if recorder.Teardown is not cleanup.Teardown or recorder.finish_process is not cleanup.finish_process:
        raise RuntimeError('Loaded recorder cleanup aliases differ from the bound helper')
    cdp, launcher = modules['cdp.py'], modules['selfplay.py']
    if (launcher.CDPConnection is not cdp.Connection or launcher.PublicLogs is not cdp.PublicLogs
            or launcher.CallDeadline is not cdp.CallDeadline or launcher.prepare_viewport is not cdp.prepare_viewport):
        raise RuntimeError('Loaded browser owner aliases differ from the bound helper')
    if cdp.Teardown is not cleanup.Teardown or cdp.bounded is not cleanup.bounded:
        raise RuntimeError('Loaded browser cleanup aliases differ from the bound helper')
    if (launcher.presentation_input is not modules['presentation_input.py']
            or modules['web_check.py'].presentation_input is not modules['presentation_input.py']):
        raise RuntimeError('Loaded presentation helper differs from the bound helper')
    return {name: {'origin': str(Path(module.__file__).resolve()),
                   'sha256': getattr(module, 'LOADED_RUNNER_SHA256' if name == 'selfplay.py' else 'LOADED_SOURCE_SHA256')}
            for name, module in modules.items()}


def loaded_crew_demo(root):
    """Bind the opt-in schedule so cached or mutated controller code cannot match."""
    module = loaded_helper(root, 'crew_demo.py')
    return {'origin': str(Path(module.__file__).resolve()),
            'sha256': module.LOADED_SOURCE_SHA256}


def source_revision(root):
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True, timeout=10).strip()
    changed = subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=root, text=True, timeout=10)
    if changed.strip():
        raise RuntimeError('Recorded capture requires a frozen tracked checkout')
    return revision


def bundle_paths(dist):
    paths = {}
    for path in sorted(dist.rglob('*')):
        if path.is_symlink() and path.is_dir():
            raise RuntimeError('Capture bundle contains an unstamped directory link')
        if path.is_file():
            paths['browser/' + str(path.relative_to(dist))] = path
    return paths


def begin(root, out, args, loaded_runner):
    revision = source_revision(root)
    runner = root / 'tools/viewer/selfplay.py'
    if digest(runner) != loaded_runner:
        raise RuntimeError('Loaded input runner differs from the frozen source')
    helpers = loaded_helpers(root)
    paths = {f'runner/{name}': root / 'tools/viewer' / name for name in RUNNER_FILES}
    paths['runner/producer.py'] = Path(__file__)
    if getattr(args, 'crew_demo', False):
        helpers['crew_demo.py'] = loaded_crew_demo(root)
        paths['runner/crew_demo.py'] = root / 'tools/viewer/crew_demo.py'
    presentation = getattr(args, 'presentation_inputs', None)
    if presentation:
        from tools.viewer import presentation_input
        presentation_input.verify(presentation)
        paths.update(presentation['artifacts'])
    sim = os.environ.get('THAW_SIM_BINARY')
    if not sim:
        raise RuntimeError('Recorded capture requires an explicit matching THAW_SIM_BINARY')
    paths['binary/sim'] = Path(sim).resolve()
    paths['binary/bridge'] = args.bridge_binary.resolve()
    creator = getattr(args, 'input_config', None)
    if creator is not None:
        paths['input/config'] = Path(creator)
        seed = tomllib.loads(Path(creator).read_text()).get('seed')
        if type(seed) is not int or type(args.input_seed) is not int or seed != args.input_seed:
            raise RuntimeError('Capture seed differs from the declared creator seed')
    if args.renderer == 'native':
        paths['binary/viewer'] = args.viewer_binary.resolve()
    else:
        dist = args.web_dist.resolve()
        paths.update(bundle_paths(dist))
    record = CaptureRecord({'source_commit': revision, 'renderer': args.renderer, 'mission': args.mission,
              'runtime_build_source_declaration': os.environ.get('THAW_RUNTIME_BUILD_SOURCE'),
              'runtime_build_source_limit': 'A declaration is not a new build. Artifact hashes bind actual bytes; retain their build record.',
              'artifacts': {name: {'path': str(path), 'sha256': artifact_digest(name, path)} for name, path in paths.items()},
              'status': 'started', 'errors': [], 'loaded_helpers': helpers}, capture_args=args)
    if args.renderer != 'native':
        record['browser_root'] = str(dist)
    if creator is not None:
        record['creator_input'] = {'seed': args.input_seed,
                                  'journal': str(out / 'session/actions.jsonl')}
    save(out, record)
    return record


def validate(root, record, recorder=None, driver=None):
    if source_revision(root) != record['source_commit']:
        raise RuntimeError('Capture source commit changed during the run')
    helpers = loaded_helpers(root)
    crew_demo = 'crew_demo.py' in record['loaded_helpers']
    if crew_demo != bool(getattr(getattr(record, 'capture_args', None), 'crew_demo', False)):
        raise RuntimeError('Optional crew input schedule changed during the capture')
    if crew_demo:
        helpers['crew_demo.py'] = loaded_crew_demo(root)
    if helpers != record['loaded_helpers']:
        raise RuntimeError('Loaded capture helpers changed during the run')
    if recorder is not None:
        from tools.viewer.session_video import SessionVideo, RecordingSendLock
        if type(recorder) is not SessionVideo:
            raise RuntimeError('Loaded recorder implementation differs from the bound helper')
        for name, method in vars(SessionVideo).items():
            if isinstance(method, classmethod):
                function, receiver = method.__func__, SessionVideo
            elif isinstance(method, staticmethod):
                function, receiver = method.__func__, None
            elif isinstance(method, types.FunctionType):
                function, receiver = method, recorder
            else:
                continue
            effective = getattr(recorder, name)
            if (getattr(effective, '__func__', effective) is not function
                    or getattr(effective, '__self__', None) is not receiver):
                raise RuntimeError(f'Loaded recorder effective method differs from the bound helper: {name}')
        if hasattr(recorder, 'send_lock'):
            from tools.viewer.cdp import check_owner
            check_owner(recorder.send_lock, RecordingSendLock)
            if (recorder.send_lock.stopped is not recorder.done
                    or getattr(recorder, 'ws', None) is not None and recorder.ws.lock is not recorder.send_lock):
                raise RuntimeError('Loaded recorder transport owner differs from the bound helper')
    if driver is not None and record['renderer'] != 'native':
        validate_browser_owner(driver, root)
    if 'browser_root' in record:
        expected = {name for name in record['artifacts'] if name.startswith('browser/')}
        if set(bundle_paths(Path(record['browser_root']))) != expected:
            raise RuntimeError('Capture browser bundle inventory changed during the run')
    for name, artifact in record['artifacts'].items():
        if artifact_digest(name, artifact['path']) != artifact['sha256']:
            raise RuntimeError(f'Capture artifact changed during the run: {name}')

    creator = record.get('creator_input')
    if creator is not None:
        with Path(creator['journal']).open() as stream:
            header = json.loads(stream.readline())
        config = Path(record['artifacts']['input/config']['path']).read_text()
        if (header.get('type') != 'header' or type(header.get('seed')) is not int
                or header['seed'] != creator['seed'] or header.get('config') != config
                or header.get('sim_sha256') != record['artifacts']['binary/sim']['sha256']
                or header.get('extra_args') != [] or header.get('external_sha256') != {}):
            raise RuntimeError('Live creator inputs differ from the captured config, seed or simulator')

    expected = {name: artifact for name, artifact in record['artifacts'].items()
                if name.startswith('presentation/')}
    if expected:
        from tools.viewer import presentation_input
        args = getattr(record, 'capture_args', None)
        presentation = getattr(args, 'presentation_inputs', None)
        if not presentation or set(presentation['artifacts']) != set(expected):
            raise RuntimeError('Live presentation input inventory differs from the capture')
        for name, artifact in expected.items():
            if (str(presentation['artifacts'][name]) != artifact['path']
                    or presentation['digests'][name] != artifact['sha256']):
                raise RuntimeError(f'Live presentation input differs from the capture: {name}')
        presentation_input.verify(presentation)
    elif getattr(getattr(record, 'capture_args', None), 'presentation_inputs', None):
        raise RuntimeError('Presentation input was added after capture start')


def validate_browser_owner(driver, root=None):
    """Bind the browser callbacks actually consumed by the live reader."""
    from tools.viewer import cdp
    selfplay = loaded_helper(Path(__file__).resolve().parents[2] if root is None else root, 'selfplay.py')
    if type(driver) is not selfplay.Browser:
        raise RuntimeError('Loaded browser driver differs from the bound helper')
    seen = set()
    for kind in selfplay.Browser.__mro__:
        for name, method in vars(kind).items():
            if name in seen:
                continue
            seen.add(name)
            if isinstance(method, classmethod):
                function, receiver = method.__func__, selfplay.Browser
            elif isinstance(method, staticmethod):
                function, receiver = method.__func__, None
            elif isinstance(method, types.FunctionType):
                function, receiver = method, driver
            else:
                continue
            effective = getattr(driver, name)
            if getattr(effective, '__func__', effective) is not function or getattr(effective, '__self__', None) is not receiver:
                raise RuntimeError(f'Loaded browser effective method differs: {name}')
    cdp.check_owner(driver.cdp, cdp.Connection)
    cdp.check_owner(driver.public_logs, cdp.PublicLogs)
    callback = driver.cdp.event_handler
    if getattr(callback, '__func__', None) is not selfplay.Browser.event or getattr(callback, '__self__', None) is not driver:
        raise RuntimeError('Loaded browser reader callback differs from the bound helper')


def save(out, record):
    (out / 'producer.json').write_text(json.dumps(record, indent=2) + '\n')


def finish(root, out, record, failed, recorder=None):
    try:
        validate(root, record, recorder)
        if not failed and (recorder is None or recorder.finished is not True):
            raise RuntimeError('Capture completion requires its bound finished recorder')
    except Exception as error:
        record['errors'].append(str(error))
        record['status'] = 'failed'
        save(out, record)
        raise
    record['status'] = 'failed' if failed else 'completed'
    save(out, record)
