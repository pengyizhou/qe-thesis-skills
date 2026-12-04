#!/usr/bin/env python3
"""qe_gemini_draft.py -- run the external writer on one task packet, check its text, and write the LaTeX body.

Run it in a terminal (or the VS Code terminal), not inside a sandbox: it calls the Antigravity CLI.

  python3 qe_gemini_draft.py install-agent            copy the two agents (paper-draft, paper-draft-guided) to ~/.gemini/config/agents/
  python3 qe_gemini_draft.py probe                    check that the writer can see an image file (run once)
  python3 qe_gemini_draft.py run <packet_dir>         write, check, revise (at most 2 revision rounds), convert
  python3 qe_gemini_draft.py tex <draft.md> [-o out.tex] [--title T --level subsection --label sec:x]

`run` leaves in <packet_dir>/out/: reply_round<N>.txt (the writer's raw reply), draft_round<N>.md,
checks_round<N>.md, and for the last round draft.md, writer_notes.md, checks.md, section.tex.
Standard library only. The helpers come from kernel.py in the folder above this file.
"""
import argparse, os, re, shlex, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
K = {}
exec(compile(open(os.path.join(SKILL, "kernel.py"), encoding="utf-8").read(), "kernel.py", "exec"), K)
ARG_LIMIT = 200_000   # bytes of prompt passed on the command line; macOS allows about 1 MB for all arguments


def call_writer(cmd, prompt, cwd, timeout):
    if len(prompt.encode("utf-8")) > ARG_LIMIT:
        sys.exit("The prompt is %d bytes, over the %d-byte limit for one command-line argument. Shorten task.md "
                 "(the full texts already sit in sources/)." % (len(prompt.encode("utf-8")), ARG_LIMIT))
    r = subprocess.run(cmd + [prompt], cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        sys.exit("The writer command failed (exit %d).\n--- stderr ---\n%s" % (r.returncode, r.stderr[-2000:]))
    return r.stdout


def image_check_setup(pk):
    """Write floats/_check.png with a fresh random number and return (number, text to append to the prompt). The print
    mode of the CLI has no image attachment: the writer sees an image only by opening the file with its own
    file-viewing tool, so every round proves that this works by asking for a number that exists only as pixels."""
    import random
    fl = os.path.join(pk, "floats")
    os.makedirs(fl, exist_ok=True)
    code = str(random.randint(100000, 999999))
    K["qe_draft_probe_png"](os.path.join(fl, "_check.png"), code)
    imgs = sorted(f for f in os.listdir(fl) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) and f != "_check.png")
    note = ("\n\n## Image files (open them; they cannot be sent inside this prompt)\n\n"
            "Open each of these files with your file-viewing tool before you write. The text of a figure listed above is not a substitute for looking at it.\n"
            + "".join("- %s\n" % os.path.join(fl, f) for f in imgs)
            + "- %s (check image: put the line `IMAGE-CHECK: <the number shown in it>` in NOTES)\n" % os.path.join(fl, "_check.png"))
    return code, note


def cmd_probe(a):
    import random, tempfile
    d = tempfile.mkdtemp(prefix="qe_probe_")
    code = str(random.randint(100000, 999999))
    K["qe_draft_probe_png"](os.path.join(d, "probe.png"), code)
    cmd = writer_cmd(a)
    reply = call_writer(cmd, "Open the image file %s with your file-viewing tool and reply with only the number shown in it." % os.path.join(d, "probe.png"), d, a.timeout)
    ok = code in reply
    print("number in the image: %s\nwriter replied: %s\nRESULT: %s" % (code, reply.strip()[:300], "PASS - the writer sees image files as images" if ok else "FAIL - the writer did not read the image"))
    sys.exit(0 if ok else 1)


def cmd_install(a):
    dst_dir = os.path.expanduser("~/.gemini/config/agents")
    os.makedirs(dst_dir, exist_ok=True)
    for src_name, dst_name in (("gemini-agent-paper-draft.md", "paper-draft.md"), ("gemini-agent-paper-draft-guided.md", "paper-draft-guided.md")):
        src, dst = os.path.join(SKILL, "references", src_name), os.path.join(dst_dir, dst_name)
        if os.path.exists(dst) and open(dst, encoding="utf-8").read() == open(src, encoding="utf-8").read():
            print("Already installed and identical:", dst)
        elif os.path.exists(dst) and not a.force:
            print("NOT replaced (it differs from the skill's version; rerun with --force to replace it):", dst)
        else:
            shutil.copy(src, dst)
            print("Installed", dst)
    print("Check with:  agy agents")


DEFAULT_MODEL = os.environ.get("QE_WRITER_MODEL", "")   # a slug from `agy models`


def writer_cmd(a):
    """The writer command without the prompt. The model is pinned with --model on the command line, never in the
    agent file: the frontmatter `model` key takes only a tier, and any other value makes the CLI skip the agent."""
    if a.writer:
        base = shlex.split(a.writer)
    else:
        base = ["agy", "--agent", a.agent] + (["--model", a.model] if a.model else []) + ["-p"]
    if a.writer_args:
        base = base[:-1] + shlex.split(a.writer_args) + base[-1:] if not a.writer else base + shlex.split(a.writer_args)
    return base


def cmd_run(a):
    pk = os.path.abspath(a.packet)
    out = os.path.join(pk, "out")
    os.makedirs(out, exist_ok=True)
    task = open(os.path.join(pk, "task.md"), encoding="utf-8").read()
    meta = K["qe_draft_read_meta"](os.path.join(pk, "meta.csv"))
    cmd = writer_cmd(a)
    prompt, text, notes, gate = task, "", "", None
    for rnd in range(a.rounds + 1):
        print("Round %d: calling the writer: %s <prompt>" % (rnd, " ".join(cmd)))
        code, img_note = image_check_setup(pk)
        reply = call_writer(cmd, prompt + img_note, pk, a.timeout)
        open(os.path.join(out, "reply_round%d.txt" % rnd), "w", encoding="utf-8").write(reply)
        text, notes, marked = K["qe_draft_extract"](reply)
        gate = K["qe_draft_gate"](text, meta)
        if code and not re.search(r"IMAGE-CHECK:\s*%s\b" % code, reply):
            gate["blocking"].insert(0, "Image check failed: open the file floats/_check.png with your file-viewing tool and put the line `IMAGE-CHECK: <the number shown in it>` in NOTES. Open the figure images the same way before you write about them.")
            gate["passed"] = False
            gate["images_seen"] = False
        else:
            gate["images_seen"] = bool(code)
        if not marked:
            gate["blocking"].insert(0, "The reply had no %s / %s markers; return the text between them." % (K["QE_DRAFT_MARK_OPEN"], K["QE_DRAFT_MARK_CLOSE"]))
            gate["passed"] = False
        open(os.path.join(out, "draft_round%d.md" % rnd), "w", encoding="utf-8").write(text + "\n")
        rep = ["# Checks, round %d" % rnd, "", "- writer command: %s <prompt>" % " ".join(cmd), "- words: %s (limit %s)" % (gate["words"], meta.get("budget_words")),
               "- mean sentence length: %s (target %s to %s; above is allowed)" % (gate["mean_sentence"], meta.get("sentence_low"), meta.get("sentence_high")),
               "- image check (the writer read a number from an image file): %s" % ("passed" if gate.get("images_seen") else "FAILED or not run"),
               "- passed: %s" % gate["passed"], "", "## Blocking"] + ["- " + b for b in gate["blocking"]] + ["", "## Reported only"] + ["- " + b for b in gate["report"]]
        open(os.path.join(out, "checks_round%d.md" % rnd), "w", encoding="utf-8").write("\n".join(rep) + "\n")
        print("  words %s, mean sentence %s, blocking findings %d" % (gate["words"], gate["mean_sentence"], len(gate["blocking"])))
        if gate["passed"] or rnd == a.rounds:
            break
        prompt = (task + "\n\n## Your previous text\n\n" + K["QE_DRAFT_MARK_OPEN"] + "\n" + text + "\n" + K["QE_DRAFT_MARK_CLOSE"] +
                  "\n\n## What to fix (revision %d of at most %d)\n\n" % (rnd + 1, a.rounds) + "\n".join("- " + b for b in gate["blocking"]) +
                  "\n\nReturn the complete revised text in the same form. Change what the list names and leave the rest as it is.\n")
    shutil.copy(os.path.join(out, "draft_round%d.md" % rnd), os.path.join(out, "draft.md"))
    shutil.copy(os.path.join(out, "checks_round%d.md" % rnd), os.path.join(out, "checks.md"))
    open(os.path.join(out, "writer_notes.md"), "w", encoding="utf-8").write(notes + "\n")
    tex = K["qe_draft_to_latex"](text, figure_dir=a.figure_dir, table_dir=a.table_dir)
    open(os.path.join(out, "section.tex"), "w", encoding="utf-8").write(tex)
    print("Done after %d revision round(s). Gate passed: %s. Files in %s" % (rnd, gate["passed"], out))
    if not gate["passed"]:
        print("The text still has blocking findings (see out/checks.md). It was NOT fixed further; decide how to go on.")
        sys.exit(2)


def cmd_tex(a):
    text = open(a.draft, encoding="utf-8").read()
    tex = K["qe_draft_to_latex"](text, section_title=a.title, level=a.level, label=a.label, figure_dir=a.figure_dir, table_dir=a.table_dir)
    o = a.output or os.path.splitext(a.draft)[0] + ".tex"
    open(o, "w", encoding="utf-8").write(tex)
    print("Wrote", o)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    i = s.add_parser("install-agent"); i.add_argument("--force", action="store_true"); i.set_defaults(f=cmd_install)
    r = s.add_parser("run"); r.add_argument("packet")
    r.add_argument("--rounds", type=int, default=2, help="revision rounds after the first text (default 2)")
    r.add_argument("--agent", default="paper-draft", help="custom agent: paper-draft (free form, default) or paper-draft-guided")
    r.add_argument("--model", default=DEFAULT_MODEL, help="model slug from `agy models` (default %(default)s; set QE_WRITER_MODEL to change the default; empty string = the CLI's own default)")
    r.add_argument("--writer", default="", help="replace the whole writer command (default: agy --agent <agent> -p); the prompt is appended as the last argument")
    r.add_argument("--writer-args", default="", help="extra arguments placed before the prompt, e.g. a model or mode flag of agy")
    r.add_argument("--timeout", type=int, default=1800)
    r.add_argument("--figure-dir", default="figures"); r.add_argument("--table-dir", default="tables"); r.set_defaults(f=cmd_run)
    pb = s.add_parser("probe"); pb.add_argument("--agent", default="paper-draft"); pb.add_argument("--model", default=DEFAULT_MODEL); pb.add_argument("--writer", default=""); pb.add_argument("--writer-args", default=""); pb.add_argument("--timeout", type=int, default=600); pb.set_defaults(f=cmd_probe)
    t = s.add_parser("tex"); t.add_argument("draft"); t.add_argument("-o", "--output"); t.add_argument("--title"); t.add_argument("--level"); t.add_argument("--label")
    t.add_argument("--figure-dir", default="figures"); t.add_argument("--table-dir", default="tables"); t.set_defaults(f=cmd_tex)
    a = p.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
