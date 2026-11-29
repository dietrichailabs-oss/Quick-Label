# Development upgrade acceptance

The new package version is 0.1.0-dev2. The previous package is rebuilt from exact earlier source d25b998085e65ebb99bad99b19295ba4f4f5a9e8 (schema 1, version dev1). This is not a retained copy of the previous historical binary.

On each disposable CI runner, build both packages in separate source trees, install dev1, run its frozen application smoke test, create synthetic schema-1 project/template/recovery files using dev1 source and its normal user-data and preferences locations, then install dev2 over dev1. Verify the installed dev2 executable can read those files without modifying their bytes, and preserves theme, units and recent projects. Verify again after uninstallation using successor source. All fixture data is synthetic. No binaries are uploaded publicly.

This is an automated hosted upgrade test, not a migration certification for physical Windows 10/11, Ubuntu or Lubuntu desktops. Results remain pending until the exact successor CI completes.
