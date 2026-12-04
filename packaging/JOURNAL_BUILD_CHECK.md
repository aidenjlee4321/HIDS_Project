# Journal reader build-folder check

This developer-only check addresses the absolute source-directory diagnostic found
in the private .89/.90 journal binaries. It does not change collection, source
authorization, runtime paths, account identities or installed service settings.
The package builder now compiles from the verified source root with relative
source/include paths. Output files remain in the separately selected private build
directory. Existing C++20/optimization/warning flags and source membership remain.

Run as an ordinary user on the existing Ubuntu26.04 ARM64 build host, using its
already prepared compiler/libsystemd inputs. Do not install dependencies, create
a new machine or change Mac settings as a side effect of this check. It executes
no service and opens no live journal. The production reader is invoked only with
`--help`; native contract/runtime tests use committed fictional inputs and doubles.

Use two distinct immutable snapshots verified by the development workflow. Their
entire collector inventories and bytes must agree. From the newer snapshot:

```sh
python3 -B tests/integration/development_journal_build_paths.py \
  --expected-manifest '<new snapshot manifest SHA256>' \
  --comparison-source '/absolute/path/to/verified/older-snapshot' \
  --comparison-manifest '<older snapshot manifest SHA256>' \
  --output '/absolute/path/to/private/new-results'
```

The script verifies both snapshots before and after execution, builds the reader
from both folders using the same current recipe, and requires whole-file equality
and absence of the two absolute source paths. Different output locations are also
used. Native journal contract/runtime regressions run with the same flags; no
runtime config, grant, stored record or root privilege is needed. Private reports
record compiler identity, source/collector pins, output hash, phases and logs.
A failed/refused run remains evidence; do not modify a manifest to make it pass.

Identical bytes here establish only this pinned compiler/input comparison on the
tested host. They do not establish whole-Debian-package reproducibility, independence
from other toolchains/system headers/libraries, general portability or new live
source acceptance. Existing installed .60/.87 and media/artifact labels remain
separate. Source-only build changes require a newly verified candidate before
claiming that an older package contains them.
