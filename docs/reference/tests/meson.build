python = import('python').find_installation('python3')

test(
  'Python unit tests',
  python,
  args: [
    '-m',
    'unittest',
    'discover',
    '-s',
    meson.current_source_dir(),
    '-p',
    'test_*.py',
  ],
  env: {
    'PYTHONPATH': join_paths(meson.project_source_root(), 'src'),
  },
)
