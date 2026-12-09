  19 | def create_connection(
  20 |     address,
  21 |     timeout=socket._GLOBAL_DEFAULT_TIMEOUT,  # noqa: SLF001 -- stdlib sentinel
  22 |     source_address=None,
  23 |     *,
  24 |     all_errors=False,
  25 | ):
  26 |     # Copied from socket.create_connection in the stdlib, with a
  27 |     # should_block_access() check on each resolved address. Resolving and
  28 |     # connecting in one place means the checked address is the one we connect
  29 |     # to, so a rebinding DNS server cannot swap it between check and use.
  30 | 
  31 |     host, port = address
  32 |     exceptions = []
  33 |     for res in socket.getaddrinfo(host, port, 0, socket.SOCK_STREAM):
  34 |         af, socktype, proto, _canonname, sa = res
  35 | 
  36 |         is_private, msg = should_block_access(sa)
  37 |         if is_private:
  38 |             raise OSError(msg)
  39 | 
  40 |         sock = None
  41 |         try:
  42 |             sock = socket.socket(af, socktype, proto)
  43 |             if timeout is not socket._GLOBAL_DEFAULT_TIMEOUT:  # noqa: SLF001 -- stdlib sentinel
  44 |                 sock.settimeout(timeout)
  45 |             if source_address:
  46 |                 sock.bind(source_address)
  47 |             sock.connect(sa)
  48 |             # Break explicitly a reference cycle
  49 |             exceptions.clear()
  50 |             return sock  # noqa: TRY300 -- copied from stdlib
  51 | 
  52 |         except OSError as exc:
  53 |             if not all_errors:
  54 |                 exceptions.clear()  # raise only the last error
  55 |             exceptions.append(exc)
  56 |             if sock is not None:
  57 |                 sock.close()
  58 | 
  59 |     if exceptions:
  60 |         try:
  61 |             if not all_errors:
  62 |                 raise exceptions[0]
  63 |             raise ExceptionGroup("create_connection failed", exceptions)
  64 |         finally:
  65 |             # Break explicitly a reference cycle
  66 |             exceptions.clear()
  67 |     else:
  68 |         raise OSError("getaddrinfo returns an empty list")
