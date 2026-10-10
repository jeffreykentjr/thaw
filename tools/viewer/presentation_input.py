"""Stage the actual presentation pack and referenced assets for input captures."""

import hashlib
import json
import math
import os
import posixpath
from pathlib import Path
import stat
import struct
from urllib.parse import unquote, urlsplit


MOUNT = '__thaw_presentation__'
MAX_PACK_BYTES = 1048576
MAX_EFFECTIVE_PACK_BYTES = 6291584
MAX_ASSET_BYTES = 67108864
LOADED_SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def finite_f32(value):
    """Use the viewer's contact representation, including rounding to f32."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(struct.unpack('<f', struct.pack('<f', value))[0])
    except (OverflowError, struct.error):
        return False


def relative(value):
    """Match the viewer's relative source contract before resolving on disk."""
    if (not isinstance(value, str) or not value or value.startswith('/')
            or '..' in value or '\\' in value or ':' in value):
        raise ValueError('Presentation paths must be nonempty relative paths')
    return value


def literal_contact_path(value):
    """Browser fetch must consume the exact literal member the stager binds."""
    relative(value)
    if any(c in value for c in '%#?') or any(ord(c) < 32 or 127 <= ord(c) <= 159 for c in value):
        raise ValueError('Contact paths must contain no URL aliases or controls')
    return value


def appearance_scenes(appearance):
    """Enumerate every scene admitted by the validated appearance contract."""
    yield appearance['scene']
    states = appearance.get('states')
    if states is not None:
        for name in ('damaged', 'inactive'):
            if states.get(name) is not None:
                yield states[name]


def document(text):
    pack = json.loads(text)
    if not isinstance(pack, dict) or set(pack) - {'version', 'root', 'resources', 'fauna', 'structures', 'station_service', 'station_layout', 'contact_sounds', 'action_sounds'}:
        raise ValueError('Unknown presentation pack fields')
    if type(pack.get('version')) is not int or pack['version'] != 1:
        raise ValueError('Presentation pack requires version 1')
    relative(pack.get('root', 'assets'))
    sounds = pack.get('contact_sounds', {})
    if not isinstance(sounds, dict) or set(sounds) - {'crystal', 'ore', 'biological'}:
        raise ValueError('Contact sounds require crystal, ore or biological')
    actions = pack.get('action_sounds', {})
    if not isinstance(actions, dict) or set(actions) - {'process_start', 'process_work', 'process_complete', 'repel_charge', 'repel', 'leviathan_retreat'}:
        raise ValueError('Unknown action sound phase')
    if sounds or actions or pack.get('station_layout') is not None:
        literal_contact_path(pack.get('root', 'assets'))
    for path in list(sounds.values()) + list(actions.values()):
        literal_contact_path(path)
        if not path.endswith('.ogg') or any(c in path for c in '#?\0'):
            raise ValueError('Contact sound must be a relative OGG path')
    for group in ('resources', 'fauna', 'structures'):
        entries = pack.get(group, {})
        if not isinstance(entries, dict):
            raise ValueError('Presentation mappings must be objects')
        for appearance in entries.values():
            if not isinstance(appearance, dict) or set(appearance) - {'scene', 'scale', 'biome', 'contacts', 'states'}:
                raise ValueError('Unknown presentation appearance fields')
            states = appearance.get('states')
            if states is not None:
                if group != 'structures':
                    raise ValueError('State scenes apply only to structure appearances')
                if (not isinstance(states, dict) or set(states) - {'damaged', 'inactive'}
                        or not any(states.get(name) is not None for name in ('damaged', 'inactive'))):
                    raise ValueError('Structure states require a damaged or inactive scene')
            if 'scene' not in appearance:
                raise ValueError('Presentation scene must end in .glb#Scene0')
            for scene in appearance_scenes(appearance):
                if not isinstance(scene, str) or not scene.endswith('.glb#Scene0'):
                    raise ValueError('Presentation scene must end in .glb#Scene0')
                relative(scene.removeprefix('embedded://'))
            scale = appearance.get('scale')
            if isinstance(scale, bool) or not isinstance(scale, (int, float)) or not math.isfinite(scale) or not .001 <= scale <= 100:
                raise ValueError('Presentation scale must be between .001 and 100')
            if appearance.get('biome') not in (None, 'geothermal_ore', 'cryo_crystal', 'xenoflora_sample', 'ice'):
                raise ValueError('Unknown presentation biome')
            contacts = appearance.get('contacts', [])
            if (not isinstance(contacts, list) or len(contacts) > 64
                    or (group != 'resources' and contacts)):
                raise ValueError('Contacts require at most 64 resource points')
            for point in contacts:
                if (not isinstance(point, list) or len(point) != 3
                        or any(not finite_f32(x) for x in point)):
                    raise ValueError('Contact points require three finite f32 coordinates')
    layout = pack.get('station_layout')
    if layout is not None:
        if not isinstance(layout, dict) or not {'scene', 'scale'} <= set(layout) or set(layout) - {'scene', 'scale', 'foundation'}:
            raise ValueError('Station layout requires scene and scale')
        if 'foundation' in layout and not isinstance(layout['foundation'], bool):
            raise ValueError('Station layout foundation must be a boolean')
        if not isinstance(layout['scene'], str) or not layout['scene'].endswith('.glb#Scene0'):
            raise ValueError('Station layout scene must end in .glb#Scene0')
        literal_contact_path(layout['scene'].removesuffix('#Scene0'))
        scale = layout['scale']
        if not finite_f32(scale):
            raise ValueError('Station layout scale must be finite f32')
        rounded_scale = struct.unpack('<f', struct.pack('<f', scale))[0]
        if not struct.unpack('<f', struct.pack('<f', .001))[0] <= rounded_scale <= 100:
            raise ValueError('Station layout scale must be between .001 and 100')
        if pack.get('station_service') is not None:
            raise ValueError('Station layout includes its own service hardware')
    service = pack.get('station_service')
    if service is not None:
        fields = {'scene', 'scale', 'offset', 'input_port', 'output_port',
                  'deposit_contact', 'process_contact'}
        if not isinstance(service, dict) or set(service) != fields:
            raise ValueError('Station service requires its scene, scale and five meter points')
        scene = service['scene']
        if not isinstance(scene, str) or not scene.endswith('.glb#Scene0'):
            raise ValueError('Station service scene must end in .glb#Scene0')
        relative(scene)
        scale = service['scale']
        if not finite_f32(scale):
            raise ValueError('Station service scale must be finite f32')
        def rounded(value):
            return struct.unpack('<f', struct.pack('<f', value))[0]
        if not rounded(.001) <= rounded(scale) <= 100:
            raise ValueError('Station service scale must be between .001 and 100')
        points = {}
        for name in fields - {'scene', 'scale'}:
            point = service[name]
            if (not isinstance(point, list) or len(point) != 3
                    or any(not finite_f32(value) for value in point)):
                raise ValueError('Station service points require three finite f32 meter coordinates')
            points[name] = [rounded(value) for value in point]
            if any(abs(value) > 10 for value in points[name]):
                raise ValueError('Station service meter coordinates must be within 10')
        delta = [rounded(a - b) for a, b in zip(points['input_port'], points['output_port'])]
        squares = [rounded(value * value) for value in delta]
        squared = rounded(rounded(squares[0] + squares[1]) + squares[2])
        distance = rounded(math.sqrt(squared))
        if points['offset'][2] <= 0 or distance < rounded(.01):
            raise ValueError('Station service requires an outward offset and distinct ports')
    return pack


def confined(root, name, dependency=False):
    if dependency:
        if not name or name.startswith('/') or '\\' in name or ':' in name or '\0' in name:
            raise ValueError('GLB dependencies must be local relative files')
    else:
        relative(name)
    path = root / name
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise ValueError('Presentation asset escapes its source root or is not a file')
    return path


def directory_fd(path):
    """Open the checked absolute directory without following changed links."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptor = os.open(path.anchor, flags)
    try:
        for part in path.parts[1:]:
            child = os.open(part, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


def bounded_read(root, path, limit):
    """Read the checked file through its root's directory descriptors."""
    parts = path.relative_to(root).parts
    descriptor = directory_fd(root)
    try:
        for part in parts[:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        file_descriptor = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                                  dir_fd=descriptor)
        try:
            stream = os.fdopen(file_descriptor, 'rb')
        except BaseException:
            os.close(file_descriptor)
            raise
        with stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError('Presentation inputs must be regular files')
            return stream.read(limit)
    finally:
        os.close(descriptor)


def glb_dependencies(content):
    """Read external buffers and images from the exact GLB JSON chunk."""
    if len(content) < 20:
        raise ValueError('Presentation GLB is truncated')
    magic, version, length = struct.unpack_from('<4sII', content)
    if magic != b'glTF' or version != 2 or length != len(content):
        raise ValueError('Presentation scene requires a complete version 2 GLB')
    chunk_length, chunk_kind = struct.unpack_from('<I4s', content, 12)
    if chunk_kind != b'JSON' or chunk_length % 4 or 20 + chunk_length > len(content):
        raise ValueError('Presentation GLB requires its complete JSON chunk')
    data = json.loads(content[20:20 + chunk_length])
    offset = 20 + chunk_length
    while offset < len(content):
        if offset + 8 > len(content):
            raise ValueError('Presentation GLB has a truncated chunk')
        size, _ = struct.unpack_from('<I4s', content, offset)
        offset += 8 + size
        if size % 4 or offset > len(content):
            raise ValueError('Presentation GLB has an invalid chunk size')
    if not isinstance(data, dict):
        raise ValueError('Presentation GLB JSON must be an object')
    dependencies = []
    for category in ('buffers', 'images'):
        entries = data.get(category, [])
        if not isinstance(entries, list) or any(not isinstance(entry, dict) for entry in entries):
            raise ValueError('GLB buffers and images require object arrays')
        for entry in entries:
            uri = entry.get('uri')
            if uri is None:
                continue
            if not isinstance(uri, str):
                raise ValueError('GLB dependency URI must be text')
            if uri.startswith('data:'):
                continue
            parsed = urlsplit(uri)
            if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment:
                raise ValueError('GLB dependencies must be local relative files')
            dependencies.append(unquote(parsed.path))
    return dependencies


def stage(source, out):
    """Return consumed native/browser inputs and the files their producer binds.

    An absent pack is handled by the caller without staging. Existing staged
    inputs are never overwritten; failed partial staging remains for diagnosis.
    """
    source = Path(source).resolve(strict=True)
    before = bounded_read(source.parent, source, MAX_PACK_BYTES + 1)
    if len(before) > MAX_PACK_BYTES:
        raise ValueError('Presentation pack exceeds the 1 MiB staging bound')
    pack = document(before)
    declared_root = source.parent / pack.get('root', 'assets')
    root = None
    assets = {}
    total = 0
    def add(name, dependency=False):
        nonlocal total, root
        if name in assets:
            return assets[name][1]
        if root is None:
            root = declared_root.resolve(strict=True)
        path = confined(root, name, dependency)
        content = bounded_read(root, path, MAX_ASSET_BYTES - total + 1)
        total += len(content)
        if total > MAX_ASSET_BYTES:
            raise ValueError('Presentation assets exceed the 64 MiB staging bound')
        assets[name] = (path, content)
        return content
    appearances = [appearance for group in ('resources', 'fauna', 'structures')
                   for appearance in pack.get(group, {}).values()]
    if pack.get('station_service') is not None:
        appearances.append(pack['station_service'])
    if pack.get('station_layout') is not None:
        appearances.append(pack['station_layout'])
    for appearance in appearances:
        for scene in appearance_scenes(appearance):
            if scene.startswith('embedded://'):
                continue
            name = scene.removesuffix('#Scene0')
            content = add(name)
            for dependency in glb_dependencies(content):
                # GLB textures commonly live beside the mesh directory. Keep
                # their relative layout, rejecting escape from the asset root.
                if dependency.startswith('/'):
                    raise ValueError('GLB dependency must be relative')
                member = posixpath.normpath(posixpath.join(posixpath.dirname(name), dependency))
                add(member, dependency=True)
    for name in list(pack.get('contact_sounds', {}).values()) + list(pack.get('action_sounds', {}).values()):
        content = add(name)
        if len(content) > 1048576:
            raise ValueError('Contact sound exceeds the 1 MiB runtime bound')
    destination = Path(out).resolve() / 'presentation-input'
    destination.mkdir(exist_ok=False)
    (destination / 'assets').mkdir()
    artifacts = {'presentation/source-pack': source}
    digests = {'presentation/source-pack': hashlib.sha256(before).hexdigest()}
    for name, (path, content) in assets.items():
        target = destination / 'assets' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        if (bounded_read(destination / 'assets', target, len(content) + 1) != content
                or bounded_read(root, path, len(content) + 1) != content):
            raise RuntimeError('Presentation asset changed during staging')
        artifacts['presentation/source/' + name] = path
        artifacts['presentation/staged/' + name] = target
        digests['presentation/source/' + name] = hashlib.sha256(content).hexdigest()
        digests['presentation/staged/' + name] = digests['presentation/source/' + name]
    native = destination / 'pack.json'
    browser = destination / 'browser-pack.json'
    for name, path, effective_root in (
            ('presentation/native-pack', native, 'assets'),
            ('presentation/browser-pack', browser, MOUNT + '/assets')):
        content = (json.dumps({**pack, 'root': effective_root}, sort_keys=True) + '\n').encode()
        # ASCII JSON can expand an input character to a six-byte escape. This
        # allows that expansion plus the changed root, with a fixed read bound.
        if len(content) > MAX_EFFECTIVE_PACK_BYTES:
            raise ValueError('Effective presentation pack exceeds its staging bound')
        path.write_bytes(content)
        if bounded_read(destination, path, len(content) + 1) != content:
            raise RuntimeError('Effective presentation pack changed during staging')
        artifacts[name] = path
        digests[name] = hashlib.sha256(content).hexdigest()
    if bounded_read(source.parent, source, MAX_PACK_BYTES + 1) != before:
        raise RuntimeError('Presentation pack changed during staging')
    return {'native_pack': native, 'browser_pack': browser, 'mount': destination,
            'artifacts': artifacts, 'digests': digests}


def artifact_digest(name, path):
    """Hash only owned bounded presentation files at a capture boundary."""
    path = Path(path)
    if name == 'presentation/source-pack':
        limit = MAX_PACK_BYTES
    elif name in ('presentation/native-pack', 'presentation/browser-pack'):
        limit = MAX_EFFECTIVE_PACK_BYTES
    elif name.startswith(('presentation/source/', 'presentation/staged/')):
        limit = MAX_ASSET_BYTES
    else:
        raise RuntimeError(f'Unknown presentation artifact: {name}')
    try:
        content = bounded_read(path.parent, path, limit + 1)
    except OSError as error:
        raise RuntimeError(f'Presentation artifact ownership changed: {name}') from error
    if len(content) > limit:
        raise RuntimeError(f'Presentation artifact exceeds its bound: {name}')
    return hashlib.sha256(content).hexdigest()


def verify(inputs):
    """Keep effective consumer paths attached to the staged inventory."""
    artifacts, digests = inputs['artifacts'], inputs['digests']
    mount = Path(inputs['mount'])
    if (not mount.is_absolute() or set(artifacts) != set(digests)
            or not {'presentation/source-pack', 'presentation/native-pack',
                    'presentation/browser-pack'}.issubset(artifacts)):
        raise RuntimeError('Presentation input binding is incomplete')
    for field, filename in (('native_pack', 'pack.json'), ('browser_pack', 'browser-pack.json')):
        name = 'presentation/' + ('native-pack' if field == 'native_pack' else 'browser-pack')
        if Path(inputs[field]) != mount / filename or Path(artifacts[name]) != mount / filename:
            raise RuntimeError(f'Effective presentation path differs from its staged inventory: {field}')
    for name, path in artifacts.items():
        if name.startswith('presentation/staged/'):
            relative = name.removeprefix('presentation/staged/')
            if (posixpath.normpath(relative) != relative or relative.startswith(('/', '../'))
                    or Path(path) != mount / 'assets' / relative):
                raise RuntimeError(f'Presentation staged path differs from its inventory: {name}')
        if artifact_digest(name, path) != digests[name]:
            raise RuntimeError(f'Presentation input changed after staging: {name}')


def native_arguments(inputs):
    if not inputs:
        return []
    verify(inputs)
    return ['--presentation-pack', str(inputs['native_pack'])]


def browser_query(inputs):
    # The viewer parses JSON text directly from this query, never a JSON URL.
    if not inputs:
        return {}
    verify(inputs)
    path = inputs['browser_pack']
    content = bounded_read(path.parent, path, MAX_EFFECTIVE_PACK_BYTES + 1)
    if (len(content) > MAX_EFFECTIVE_PACK_BYTES
            or hashlib.sha256(content).hexdigest() != inputs['digests']['presentation/browser-pack']):
        raise RuntimeError('Browser presentation pack changed after staging')
    return {'pack': content.decode()}
