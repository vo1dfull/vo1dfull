<p align="center">
  <a href="https://adarshchaudhary.xyz">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
      <img src="assets/banner-light.svg" width="100%" alt="vo1dfull. The o is a black hole: scattered dots fall in from the left, neat rows come out on the right. curiosity in ; systems out">
    </picture>
  </a>
</p>

<p align="center">
  <b>Adarsh Chaudhary</b>, computer science and cybersecurity student
  <br><br>
  <a href="https://adarshchaudhary.xyz">portfolio</a> &nbsp;&nbsp;
  <a href="https://www.linkedin.com/in/adarshchaudharycs">linkedin</a> &nbsp;&nbsp;
  <a href="mailto:ad7rshchaudhary@gmail.com">email</a> &nbsp;&nbsp;
  <a href="https://www.instagram.com/ad7rrsh">instagram</a>
</p>

I like knowing how things work under the hood, mostly operating systems and networks, and how they break. I'm still early in this, and a lot of what's here I made to learn something.

## work

### [offerhound](https://github.com/vo1dfull/offerhound)

<a href="https://github.com/vo1dfull/offerhound">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/offerhound-dark.svg">
    <img src="assets/offerhound-light.svg" width="100%" alt="One real run as planets drawn to scale, each smaller than the last. 8,188 jobs found, 2,640 still fresh, 968 at the right level, 234 in the right role, and a tiny planet with 22 moons for the 22 good matches.">
  </picture>
</a>

A job hunting tool. It reads company job boards, drops the jobs that don't fit you, and rewrites your resume for the ones that do, using only what's true about you. The picture is a real run from 2 December, one dot per job, so the planets are to scale. The lit side of each planet is what made it to the next one, and the 22 moons are the jobs worth reading.

Written in Python, and the core has no dependencies. You can [try it in your browser](https://vo1dfull.github.io/offerhound/app/) or [read more about it](https://vo1dfull.github.io/offerhound/).

### [sizehound](https://github.com/vo1dfull/rust-systems-lab/tree/main/sizehound)

<a href="https://github.com/vo1dfull/rust-systems-lab/tree/main/sizehound">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/sizehound-dark.svg">
    <img src="assets/sizehound-light.svg" width="100%" alt="A drive drawn as a planet with rings, one ring per folder. Games takes 178 GiB, Users 134, Virtual Machines 45, Backups 30, and everything else 75.">
  </picture>
</a>

Shows you what's eating your disk. You can browse a whole drive, search it and find duplicate files, and it never changes or deletes anything. On Windows it can skip listing folders and read the NTFS file table straight off the drive. On a drive with 1.2 million files, the first scan took 12 to 18 seconds that way and 4 to 8 minutes the normal way.

The picture is a made-up example drive from the repo. The bigger the ring, the more space that folder takes, so here the games are the problem.

Written in Rust. You can [download it](https://github.com/vo1dfull/rust-systems-lab/releases/latest) for Windows, macOS and Linux. It's part of [rust-systems-lab](https://github.com/vo1dfull/rust-systems-lab), where I'm learning Rust, and there's [a guide](https://github.com/vo1dfull/rust-systems-lab/blob/main/sizehound/docs/learn.md) if you want to learn from the code too.

### [threathunter](https://github.com/vo1dfull/security-lab/tree/main/threathunter)

<a href="https://github.com/vo1dfull/security-lab/tree/main/threathunter">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/threathunter-dark.svg">
    <img src="assets/threathunter-light.svg" width="100%" alt="A comet swings past 10 planets in order: password guessing, root login, new root account, watchdog script, implant hides in memory, backdated cron job, and four more. 7 asteroids are unrelated.">
  </picture>
</a>

Checks a Linux machine for signs of a break-in, works out which ones belong to the same attack, and puts them in order. It can also kick the attacker out, and it freezes their processes before removing anything so nothing can restart itself. The picture is the test attack from the repo, where 10 of the 17 things it found were one break-in. Each planet is something the attacker did, in order, and the asteroids had nothing to do with it.

Written in Bash. It's part of [security-lab](https://github.com/vo1dfull/security-lab), and [this page](https://github.com/vo1dfull/security-lab/blob/main/threathunter/docs/ATTACK_STORYLINE.md) explains how it links things together.

## now

<table>
  <tr><td><b>learning</b></td><td>Rust (ownership, memory safety), C++ and problem solving</td></tr>
  <tr><td><b>digging into</b></td><td>Linux, operating systems, network protocols</td></tr>
  <tr><td><b>practising</b></td><td>security, in labs and by building my own tools</td></tr>
  <tr><td><b>also using</b></td><td>Python, Bash, JavaScript, Java, Git, VS Code</td></tr>
</table>

## repository galaxy

<a href="https://github.com/vo1dfull?tab=repositories">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/vo1dfull/vo1dfull/galaxy/galaxy-dark.svg">
    <img src="https://raw.githubusercontent.com/vo1dfull/vo1dfull/galaxy/galaxy-light.svg" width="100%" alt="A slowly turning spiral galaxy with my repositories orbiting it as planets">
  </picture>
</a>

<p align="center"><sub>Bigger planets have more commits from the past year. Updates every Monday.</sub></p>

## outside the terminal

<img src="assets/workstation.png" align="right" width="32%" alt="A little corner of the internet">

Mostly gaming, and I follow the industry side of it too. I also end up in rabbit holes about how random things work.

If you want to talk tech or build something together, [email me](mailto:ad7rshchaudhary@gmail.com).

<br clear="both">

<p align="center">
  <code>[ process exited with code 0 ]</code>
  <br>
  <sub>see you in the logs</sub>
</p>
