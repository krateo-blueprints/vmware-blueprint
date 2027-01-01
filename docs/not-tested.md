---
type: Reference
title: Not tested
description: What only a real vCenter can show. Until then the blueprints stay alpha.
resource: vmware-blueprint
tags: [krateo, vmware, tests]
timestamp: 2027-01-01T00:00:00+00:00
---
# Not tested

On 1 January 2027 the published charts 0.1.1 ran through Krateo in a test cluster against the simulated vCenter `vcsim`, with VM Operator 1.10.0: set up the operator,
order two machines with the same name, refuse wrong orders, switch off, resize, switch on, delete, remove the operator and set it up again. All checks
passed. **They have never run against a real vCenter.**

A simulator can't show these, so they stay open:

| Open | Why |
|---|---|
| Logging in with the SSH key | the simulated machine runs no operating system |
| User, key and host name through cloud-init | same |
| Ready with a real machine, also after it was off | the simulated machine can't report that it has started; the test sets its report by hand |
| The address in the status | needs DHCP and VMware Tools |
| Shutting down cleanly, and cutting the power after five minutes | same |
| Real images: EFI, virtual hardware versions, licence texts, more than one disk | the simulator has one tiny image |
| A larger disk inside the machine | needs a file system |
| Storage policies, and disks on the datastores they choose | simulated without an effect |
| Networks: standard, distributed, NSX | only a distributed port group by name |
| The least rights the vCenter account needs | the simulator checks none |
| A wrong, changed or expired login | the simulator accepted any password in the trial |
| More than one server: placement, failure of a server, moving machines | not simulated |
| Load: many machines at once, and how long an order takes | no meaning in a simulator |
