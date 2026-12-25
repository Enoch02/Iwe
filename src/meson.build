pkgdatadir = get_option('prefix') / get_option('datadir') / meson.project_name()
moduledir = pkgdatadir / 'iwe'
gnome = import('gnome')
blueprints = custom_target('blueprints',
  input: files('ui/window.blp'),
  output: '.',
  command: [find_program('blueprint-compiler'), 'batch-compile', '--minify', '@OUTPUT@', meson.current_source_dir() / 'ui', '@INPUT@'],
)

gnome.compile_resources('iwe',
  'iwe.gresource.xml',
  gresource_bundle: true,
  install: true,
  install_dir: pkgdatadir,
  dependencies: blueprints,
)

python = import('python')

conf = configuration_data()
conf.set('PYTHON', python.find_installation('python3').full_path())
conf.set('VERSION', meson.project_version())
conf.set('localedir', get_option('prefix') / get_option('localedir'))
conf.set('pkgdatadir', pkgdatadir)

configure_file(
  input: 'iwe.in',
  output: 'iwe',
  configuration: conf,
  install: true,
  install_dir: get_option('bindir'),
  install_mode: 'rwxr-xr-x'
)

iwe_sources = [
  'iwe/__init__.py',
  'iwe/main.py',
  'iwe/window.py',
]

install_data(iwe_sources, install_dir: moduledir)
