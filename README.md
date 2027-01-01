# VMware virtual machines for Krateo

Two blueprints with which a person orders a Linux virtual machine in the organisation's own vCenter from a short form.

| Blueprint | For | What it does |
|---|---|---|
| [`vm-operator`](blueprints/vm-operator) | the platform team, once per cluster | installs VMware's open-source VM Operator 1.10.0 and connects it to one vCenter |
| [`vmware-virtual-machine`](blueprints/vmware-virtual-machine) | everybody | one machine: size, image, disk, SSH key, on or off |

## Read this first

**This is community software outside VMware's own platform. We know of no vendor support for running it this way.** VMware develops VM
Operator as a part of its vSphere platform and installs it there itself. We run it on an ordinary Kubernetes cluster. That takes a few
permanent adaptations ([docs/adaptations.md](docs/adaptations.md)), which have to be checked again for every new version
([docs/update.md](docs/update.md)). If something breaks, don't expect to be able to open a case with the vendor.

**Level: alpha. Not tested with a real vCenter.** The list of what a simulator can't show is in
[docs/not-tested.md](docs/not-tested.md).

**The vendor publishes no image of the operator.** This repository builds it from the vendor's source without changes, with
[image/Dockerfile](image/Dockerfile), and publishes it as `ghcr.io/krateo-blueprints/vm-operator`. You can use your own copy instead.

## Documentation

- [docs/index.md](docs/index.md): overview
- [docs/rights.md](docs/rights.md): what the operator may do, compared with the vendor's manifest
- [docs/adaptations.md](docs/adaptations.md): what differs from VMware's platform
- [docs/update.md](docs/update.md): moving to a new version
- [docs/not-tested.md](docs/not-tested.md): what is open

## Licences

This repository is under the Apache License 2.0. The definitions and webhooks in `blueprints/vm-operator/chart/files` come from VM Operator,
Copyright Broadcom, Inc., also Apache License 2.0; its licence and notice are in `files/third-party`. VMware and vSphere are trademarks of
their owner. This project is not affiliated with or endorsed by it.
