"""Pointer input through the owned headless Mutter's private D-Bus."""

import hashlib
from pathlib import Path
import ctypes as C
import ctypes.util
import math
import re

LOADED_SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


class MutterInput:
    def __init__(self, runtime):
        self.gio = C.CDLL(ctypes.util.find_library('gio-2.0'))
        self.glib = C.CDLL(ctypes.util.find_library('glib-2.0'))
        self.object = C.CDLL(ctypes.util.find_library('gobject-2.0'))
        self.connection = None
        self.session = None
        self.gio.g_dbus_connection_new_for_address_sync.argtypes = [C.c_char_p, C.c_int, C.c_void_p, C.c_void_p, C.POINTER(C.c_void_p)]
        self.gio.g_dbus_connection_new_for_address_sync.restype = C.c_void_p
        self.gio.g_dbus_connection_call_sync.argtypes = [C.c_void_p, C.c_char_p, C.c_char_p, C.c_char_p, C.c_char_p, C.c_void_p, C.c_void_p, C.c_int, C.c_int, C.c_void_p, C.POINTER(C.c_void_p)]
        self.gio.g_dbus_connection_call_sync.restype = C.c_void_p
        self.glib.g_variant_parse.argtypes = [C.c_void_p, C.c_char_p, C.c_void_p, C.c_void_p, C.POINTER(C.c_void_p)]
        self.glib.g_variant_parse.restype = C.c_void_p
        self.glib.g_variant_print.argtypes = [C.c_void_p, C.c_int]
        self.glib.g_variant_print.restype = C.c_void_p
        self.glib.g_variant_unref.argtypes = [C.c_void_p]
        self.glib.g_free.argtypes = [C.c_void_p]
        self.glib.g_error_free.argtypes = [C.c_void_p]
        self.object.g_object_unref.argtypes = [C.c_void_p]
        # Never use the caller's desktop bus. Native creates this socket in
        # the same temporary runtime as its owned compositor.
        address = f'unix:path={runtime}/input-bus'.encode()
        error = C.c_void_p()
        self.connection = self.gio.g_dbus_connection_new_for_address_sync(address, 9, None, None, C.byref(error))
        if not self.connection:
            self._error(error, 'connect to private input bus')
        try:
            reply = self._call('/org/gnome/Mutter/RemoteDesktop',
                               'org.gnome.Mutter.RemoteDesktop', 'CreateSession')
            match = re.search(r"'(/org/gnome/Mutter/RemoteDesktop/Session/[A-Za-z0-9_]+)'", reply)
            if not match:
                raise RuntimeError('Owned compositor returned no input session')
            self.session = match[1]
            self._session('Start')
        except Exception:
            self.close()
            raise

    def _error(self, error, operation):
        class Error(C.Structure):
            _fields_ = [('domain', C.c_uint), ('code', C.c_int), ('message', C.c_char_p)]
        message = C.cast(error, C.POINTER(Error)).contents.message.decode(errors='replace') if error else 'no error detail'
        if error:
            self.glib.g_error_free(error)
        raise RuntimeError(f'Cannot {operation}: {message}')

    def _call(self, path, interface, method, arguments=None):
        parameters = None
        error = C.c_void_p()
        if arguments:
            parameters = self.glib.g_variant_parse(None, arguments.encode(), None, None, C.byref(error))
            if not parameters:
                self._error(error, 'encode native input')
        try:
            reply = self.gio.g_dbus_connection_call_sync(self.connection,
                b'org.gnome.Mutter.RemoteDesktop', path.encode(), interface.encode(),
                method.encode(), parameters, None, 0, 2000, None, C.byref(error))
            if not reply:
                self._error(error, method)
            try:
                value = self.glib.g_variant_print(reply, 0)
                try:
                    return C.string_at(value).decode()
                finally:
                    self.glib.g_free(value)
            finally:
                self.glib.g_variant_unref(reply)
        finally:
            if parameters:
                self.glib.g_variant_unref(parameters)

    def _session(self, method, arguments=None):
        return self._call(self.session, 'org.gnome.Mutter.RemoteDesktop.Session', method, arguments)

    def motion(self, dx, dy):
        if not all(math.isfinite(value) for value in (dx, dy)):
            raise ValueError('Native pointer movement must be finite')
        self._session('NotifyPointerMotionRelative', f'(double {dx}, double {dy})')

    def button(self, pressed):
        self._session('NotifyPointerButton', f'(int32 272, {str(bool(pressed)).lower()})')

    def scroll(self, delta):
        if isinstance(delta, bool) or not isinstance(delta, (int, float)) or not math.isfinite(delta):
            raise ValueError('Native wheel movement must be finite')
        if delta == 0:
            return
        steps = round(delta / 40) or (1 if delta > 0 else -1)
        self._session('NotifyPointerAxisDiscrete', f'(uint32 0, int32 {steps})')

    def close(self):
        if self.connection:
            if self.session:
                try:
                    self._session('Stop')
                except RuntimeError:
                    pass
            self.object.g_object_unref(self.connection)
            self.connection = None
            self.session = None
