#!/usr/bin/env python3
# main.py
# Copyright  {{cookiecutter.author_name}} {% now 'utc', '%Y' %}.
#
# License: {{cookiecutter.license}}
#
# provided skeleton by D.S. Leonard, MIT licensed.

#Setup useful verbosity controls for messaging and shell command execution via qx:
#see https://github.com/DSLeonard-coding/qx
import os

from dsleonard_qx import Qx  # noqa so linters won't move this # type: ignore
#From bash, use export {{cookiecutter.project_pkg}}_DEBUG="True" to enable debug output

#create a qx instance, values
{% if cookiecutter.install_command_entry_point  %}
#Optionally could provide a prefix="{{cookiecutter.project_pkg}}" for logging, but
#for a top-level app it's not needed:
# This does NOT enable debug output.  It's actually the default.
# It just means commands run with qx are at debug ouput level by default.
qx=Qx(out_lvl=Qx.DEBUG, echo_lvl=Qx.DEBUG)  #  DEBUG is default anyway.
{% else %}
qx=Qx(out_lvl=Qx.DEBUG, echo_lvl=Qx.DEBUG,prefix="{{cookiecutter.project_pkg}}: ") #DEBUG is default anyway.
{% endif %}
#add some aliases if desired, tedious way, but editors can't follow the runtime version.
#For quick scripts you can just do Qx(...).export_helpers() above to get them all:
msg, dbg, warn, error = qx.msg, qx.dbg, qx.warn, qx.error   #  trace and qxv also available.


# Edit default output severity for qx command echoing and stdout, and set pretend

{% if cookiecutter.install_command_entry_point  %}
#For apps, set the qx verbosity thresholds.  Libraries skip this.
#Can also use QX_DEBUG QX_DEBUG_ALL, QX_<prefix>_DEBUG or QX_PRETEND..., etc.
#    env variables, see dsleonard-qx docs at github.com/DSLeonard-coding/qx
Qx.verbosity_thresholds(verbose_thrsh=Qx.INFO)
{% endif %}

#Names available
#from  '{{cookiecutter.project_pkg}}'.core import *
__all__=[
    '{{cookiecutter.project_pkg}}',
]
# Set __export__all__ to True to elevate names in __all__ to package level,  ie now
# from '{{cookiecutter.project_pkg}}' import *
# For single-class modules, this prevents my_class.MyClass() redundancy or manual __init__.py maintenance.
__export_all__ = True

{% if cookiecutter.install_command_entry_point  %}
#Main entry point for project.
#Edit project.scripts in pyproject.toml if you rename it, or to change the cli name
{% else %}
#Edit project.scripts in pyproject.toml if you rename it, or to change the cli name
{% endif %}
def {{cookiecutter.project_pkg}}():
    msg("This is {{cookiecutter.project_pkg}}")  #qx.INFO level message
    msg("Edit this code in src/{{cookiecutter.project_pkg}}/main.py")  #qx.INFO level message

    # print a command and its output, could just use verbose_lvl instead:
    qx(f'echo Hello World',out_lvl=Qx.INFO,echo_lvl=Qx.INFO)
    msg('export QX_DEBUG_ALL="True" and run again to see debugging messages')
    dbg('This method only displays with the environment variable QX_DEBUG_ALL = "True"')

