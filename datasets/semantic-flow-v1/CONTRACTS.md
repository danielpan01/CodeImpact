# Source contracts and audit boundary

The test environment is a scenario. The repository has no lock for
aiohttp. The inherited [HTTP model](../http-dispatch-v1/PROOF.md)
uses aiohttp 3.9.5 and the Python 3.10 model. Assume the documented
ordinary async driver, a working event loop and fixture service, and
no out-of-tree monkeypatches. Require pytest 7.4.4, pytest-aiohttp
1.0.5 and auto mode in both authenticated driver records. Assume
aiosignal 1.3.1 and **pure Python** frozenlist 1.4.1 for registration.
Unknown or conflicting driver settings, version overrides, extension
semantics and other constructors do not establish this proof. Pass
`scenario=None` to the experimental engine to withhold the scenario.
The receiver reference omits both additions.

The imported BasicAuth constructor rejects missing values and a colon
in the login. Accept one or two short ASCII strings with the default
encoding. No authentication, encoding operation or network response is
inferred. TraceConfig uses the default context factory and fresh signals.
Appending the local callback uses mutable sequence insertion before
freeze. It does not send a request or establish callback delivery.
The first established operation is the retry option field assignment or
normalization. Preserve every intermediate call site in both revisions.

## Source record

Read the following tagged blobs as text over HTTPS. SHA-256 pins identify
the exact bytes inspected. The experiment makes no network requests and
never loads these packages. Constructor definitions and the
[tracing source](https://docs.aiohttp.org/en/v3.9.5/_modules/aiohttp/tracing.html)
are also published by aiohttp.

| Input | Relevant lines | SHA-256 |
| --- | --- | --- |
| [aiohttp/v3.9.5/aiohttp/helpers.py](https://raw.githubusercontent.com/aio-libs/aiohttp/v3.9.5/aiohttp/helpers.py) | 117–132 | `100675574a467efdb146259f863b9b06a80b048d1a2be097954958b2cdc4633a` |
| [aiohttp/v3.9.5/aiohttp/tracing.py](https://raw.githubusercontent.com/aio-libs/aiohttp/v3.9.5/aiohttp/tracing.py) | 47–55, 111, 129–130, 356 | `5bde20160c45b5748158c5386a36eb387eb5989e261254667f2c4d530e85c080` |
| [aiohttp/v3.9.5/aiohttp/__init__.py](https://raw.githubusercontent.com/aio-libs/aiohttp/v3.9.5/aiohttp/__init__.py) | 41, 89 | `7f83d04242c7236a20fca0a12f2688cd3d6239321a8ed993eb6c877e99fe5e15` |
| [aiosignal/v1.3.1/aiosignal/__init__.py](https://raw.githubusercontent.com/aio-libs/aiosignal/v1.3.1/aiosignal/__init__.py) | 7–20 | `cd035f15845277ce1bb30be916ff195a312be43798c15dcb5db312ca8db6db6b` |
| [frozenlist/v1.4.1/frozenlist/__init__.py](https://raw.githubusercontent.com/aio-libs/frozenlist/v1.4.1/frozenlist/__init__.py) | 17–31, 71–75, 89–96 | `86b49085fba331acf50569477f0b9516b3c3d36fa908aee31b87bd15a0990a63` |
