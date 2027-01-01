---
type: Component
title: VMware virtual machines
description: Two Krateo blueprints, one that installs VMware's open-source VM Operator for one vCenter and one with which people order virtual machines.
resource: vmware-blueprint
tags: [krateo, blueprint, vmware]
timestamp: 2027-01-01T00:00:00+00:00
---
# Overview

```
order of vmware-virtual-machine -> VirtualMachine, VirtualMachineClass -> VM Operator -> vCenter
                                     (Kubernetes objects)                (vm-operator)
```

The two are separate on purpose. An operator exists once per cluster and belongs to the platform team. An order that brought its own operator would clash
with the next order.

`vmware-virtual-machine` finds out from the object `Zone` named `vmware` in its namespace whether machines are allowed there and on which network.
`vm-operator` writes that object for each namespace in its list.

- [adaptations.md](adaptations.md): what differs from VMware's platform, and why
- [rights.md](rights.md): the operator's rights
- [update.md](update.md): moving to a new version
- [not-tested.md](not-tested.md): what is open
- [log.md](log.md): what changed
