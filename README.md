# CareerOps Public Feed

A small GitHub Actions job that collects recent public internship links for
review on a phone or import into CareerOps. The job runs on GitHub Mondays and
Thursdays at 8:17 a.m. Pacific. It uses Python's standard library and a
standard Linux runner in this public repository.

- [Latest shortlist](latest.md)
- [One URL per line for CareerOps](careerops-import.txt)
- [Workflow and run history](../../actions/workflows/refresh.yml)

Import links using CareerOps bulk import when the PC is online. Each report
contains up to 30 active, visible listings from the public upstream feed.
Opening a link takes you to the application page.

Run `python -B refresh.py` from the repository root to refresh a local copy.
In GitHub, open the workflow and select **Run workflow** to refresh on demand.
The workflow publishes only the report and URL list.

The feed is maintained by Simplify and Pitt CSC. This repository contains
the original refresh utility and links to selected public listings.
[Upstream internship feed](https://github.com/SimplifyJobs/Summer2027-Internships)

The refresh utility is available under the [MIT license](LICENSE).
