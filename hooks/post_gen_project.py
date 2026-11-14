#(C) D.S. Leonard 2025
# MIT,  use with attribution only.
# Bootstrap coordinator to launch a full env project.

import subprocess
import os
import sys
import traceback
import venv
import shutil
from pathlib import Path

use_local_deps = {{ cookiecutter._use_local_deps }}
dsleonard_git_tools_path = "{{ cookiecutter._dsleonard_git_tools_path }}"
dsleonard_cc_rc_merge_path ="{{ cookiecutter._dsleonard_cc_rc_merge_path }}"
dsleonard_qx_path ="{{ cookiecutter._dsleonard_qx_path }}"
keep_scaffolding = "{{ cookiecutter._keep_scaffolding | default('') }}".lower() in ("true", "yes", "1")

#from post_gen_resources import post_gen_runner
sys.path.append('post_gen_resources/')
from find_or_install_uv import find_or_install_uv

def local_deps_banner():
    red = "\033[1;37;41m"; off = "\033[0m"
    bar = "!" * 72
    print(f"\n{red}{bar}{off}")
    print(f"{red}  LOCAL DEPENDENCY MODE: this project is NOT using released packages.{off}")
    print(f"{red}  Unset _use_local_deps in ~/.cookiecutterrc and retest before publishing.{off}")
    print(f"{red}{bar}{off}\n")

def ignore_scaffolding(cwd):
    """Keep post_gen_resources out of git unless we're debugging."""
    if keep_scaffolding:
        return
    gitignore = Path(cwd) / ".gitignore"
    entry = "post_gen_resources/"
    existing = gitignore.read_text().splitlines() if gitignore.exists() else []
    if entry not in existing:
        with gitignore.open("a") as f:
            f.write(("\n" if existing and existing[-1] != "" else "") + entry + "\n")

def cleanup(cwd, venv_dir):
    if keep_scaffolding:
        print("Debug: leaving post_gen_resources and its .venv in place.")
        return
    os.chdir(cwd)
    for target in (Path(venv_dir), Path("post_gen_resources")):
        try:
            shutil.rmtree(target)
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"Cleanup: could not remove {target}: {e}")


def main():
    print("Running post generation script...")
    if use_local_deps:
        local_deps_banner()

    try:
        #if it's already setup, we'll just get the exe:
        cwd=os.getcwd()
        resource_dir = "post_gen_resources"
        venv_dir = Path(".venv")
        #        python_exe, uv_bin = provision_venv(venv_dir, toml_dir=resource_dir)
        uv_bin = find_or_install_uv(venv_dir, toml_dir=resource_dir)
        os.chdir(cwd)

        # the final pyproject.toml was masked to keep uv away from it during provisioning.
        os.rename("pyproject.template.toml", "pyproject.toml")
    except Exception as e:
        print(f"Error occurred in post-project environment setup {e}")
        sys.exit(1)

    ignore_scaffolding(cwd)
    resource_dir_path = Path(resource_dir)
    os.chdir(resource_dir_path)
    try:
        reqs_file = Path("requirements.txt")
        overrides_file = Path("overrides.txt")
        pyproject_file =  Path("pyproject.toml")

        if use_local_deps:
            print("Configuring local dependency overrides.")
            overrides_content = (
                #These should already be provided in project@file:///path  format
                f"{dsleonard_git_tools_path}\n"
                f"{dsleonard_cc_rc_merge_path}\n"
                f"{dsleonard_qx_path}\n"
            )

            overrides_file.write_text(overrides_content)

            print("Ensuring virtual environment exists...")
            venv_cmd = [uv_bin, "venv", venv_dir, "--allow-existing"]
            subprocess.run(venv_cmd, check=True)

            lock_file = Path("uv.lock")

            if lock_file.exists():
                requirements_in = "requirements.in"
                compile_target = str(requirements_in)
                print("Found existing uv.lock. Exporting baseline...")
                export_cmd = [
                    uv_bin, "export",
                    "-q", #Quiet
                    "--locked",
                    "--format", "requirements-txt",
                    "-o", compile_target,
                ]
                subprocess.run(export_cmd, check=True)
            else:
                print("No uv.lock found. Compiling fresh from pyproject.toml...")
                compile_target = str(pyproject_file)

            compile_cmd = [
                uv_bin, "pip", "compile",
                "-q",  # Quiet
                compile_target,
                "-o", str(reqs_file),
                "--override", str(overrides_file)
            ]

            print("Compiling requirements...")
            subprocess.run(compile_cmd, check=True)
            # lock the requirements.txt into the venv
            sync_cmd = [uv_bin, "pip", "sync", str(reqs_file), "--prefix", str(venv_dir)]

            print("Syncing environment...")
            subprocess.run(sync_cmd, check=True)

            print(f"Executing post-gen runner... with {uv_bin}")
            os.chdir(cwd)
            subprocess.run([
                uv_bin, "run",
                "--no-sync",
                "--project", resource_dir,
                f"{resource_dir}/post_gen_runner.py", uv_bin
            ], check=True)

        else:
            os.chdir(cwd)
            print(f"Executing post-gen runner... with {uv_bin}")
            subprocess.run([
                uv_bin, "run",
                "--project", resource_dir,
                f"{resource_dir}/post_gen_runner.py", uv_bin
            ], check=True)


    except subprocess.CalledProcessError as e:
        print(f"Error running post_gen_runner.py")
        cleanup(cwd, os.path.join(cwd, resource_dir_path, venv_dir))
        sys.exit(0)

    cleanup(cwd, os.path.join(cwd,resource_dir_path,venv_dir))
    if use_local_deps:
        local_deps_banner()

if __name__ == "__main__":
    main()
    sys.exit(0)
