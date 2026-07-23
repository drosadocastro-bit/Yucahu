# Clean Republish Checklist

The private research workspace and the public repository must not share a push
remote after the old public repository is deleted.

## Before Deletion

- Confirm the clean candidate passes its synthetic tests.
- Confirm `python scripts/audit_public_content.py` passes.
- Confirm its Git history contains only the new sanitized root commit.
- Preserve the full private workspace locally.

## Containment

Before recreating the public repository, disable or remove the old `origin`
remote in the private workspace. This prevents an accidental push of its prior
history to the newly-created repository.

## Recreate

1. Delete the old public repository through the hosting service.
2. Create a new empty repository named `Yucahu` without generated starter files.
3. Add that repository as `origin` only inside the clean candidate.
4. Push the clean candidate's `main` branch.
5. Verify the public file tree and commit count in the web interface.
6. Re-run the public-content audit from a fresh clone.

Deleting and recreating a repository removes the normal hosted history, but it
cannot retract copies that another party may already have downloaded. This is
why prompt containment and a clean replacement are both important.
