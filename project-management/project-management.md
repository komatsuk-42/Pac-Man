# Project Management

## Project Overview

This project aimed to recreate Pac-Man as faithfully as possible. In addition, original features were implemented to improve the user experience.

Development started on September 8, 2026, and was completed on October 19, 2026. The project was developed by two members: kkitagaw and komatsuk.

<br>

## Project Timeline

At the beginning of development, no detailed schedule was created; only broad goals were established. The initial goal was to complete the project by the end of September 2026, with the basic features completed one week before the planned completion date, followed by the implementation of additional features.

In practice, the project was completed on October 19, 2026, which was significantly later than the initial target. Additional features were also implemented before the basic features had been completed, so the project progressed differently from the originally planned order.

For the details and chronology of individual development tasks, see the [branch history](branches.md).

<br>

## Development Approach

Development was organized by creating a branch for each feature, then opening a pull request and merging the work into `main` after it was completed. Branch names included a prefix identifying the person responsible: `kkita/` refers to kkitagaw, and `kota/` refers to komatsuk.

Commit messages generally followed the `<Type>: <subject>` format, with types such as `feat`, `fix`, `chore`, and `test` used to classify changes. In practice, `test` was not used because test code was included in the same commits as the related implementation instead of being committed separately.

When creating a pull request, we described the behavior that should be checked in its comments, and the other member performed the verification. Since we met in person every day, we frequently discussed progress and implementation decisions.

<br>

## Team Organization

At the beginning of development, responsibilities were not assigned in a fixed manner. After development had progressed for some time, we divided the main areas of responsibility. kkitagaw handled screens outside gameplay, such as the title and settings screens, as well as creating the game sounds and implementing the parser. komatsuk handled gameplay-related features, including the player, ghosts, map, and stage progression. komatsuk also integrated the two members' areas of responsibility and prepared the project management documents.

The next feature to implement was decided through an oral discussion whenever either member had reached a natural stopping point in their current task. Implementation decisions and responses to problems were also discussed mainly in person.

Because we communicated frequently and paid attention to avoiding conflicts and integration failures, no major problems occurred. However, task division tended to be improvised, which could have been risky for a team unable to communicate as closely. It may also have been better to divide tasks more finely and have both members work together on individual features.

<br>

## Acceptance Testing

No independent acceptance test plan was created before or during development. For each pull request, we performed a code review and operated the game to verify its behavior. This verification was performed every time a pull request was merged into `main`.

The verification covered the features added or changed in each pull request. However, because the test plan was insufficient, it was difficult to find minor in-game bugs that did not cause a crash. To improve this, we believe that test-driven development should be adopted in the future by writing test code in advance and then implementing the corresponding features.

<br>

## Reflections

The project specifications were not sufficiently detailed before development began. Since we had not decided in advance which parts to prioritize and which parts to compromise on, implementation priorities became unclear and it was difficult to maintain an overall view of the project.

The test plan was also insufficient. We should have performed unit testing through test-driven development, while carrying out integration testing at appropriate points as features were combined.

There were also problems with task division. Instead of implementing features as completely independent units, we should have maintained a working state at all times and added features to it. We should also have clearly divided the tasks and managed the schedule by setting deadlines for individual tasks.

Documentation should have been created in parallel with implementation. This would have made the specifications clearer and prevented the documentation from becoming outdated relative to the implementation.

Relying too heavily on oral communication during development was another issue. Although discussions allowed us to proceed with the work, we did not have a sufficient method for recording decisions and progress.

As these problems accumulated, motivation declined during development and the completion of the project was significantly delayed.

<br>

## Related Documents

- [Branch history](branches.md): A list of branches organized by pull request merge date
- [Statistics](statistics.md): Statistics based on the Git history