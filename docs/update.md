---
type: Runbook
title: Moving to a new version of VM Operator
description: The steps and what has to be read again, because the vendor doesn't test this way of running it.
resource: vm-operator
tags: [krateo, vmware, runbook]
timestamp: 2027-01-01T00:00:00+00:00
---
# A new version

The vendor tests new versions on its own platform only, so every update is work of our own:

1. **Image:** set the new tag's commit in [image/Dockerfile](../image/Dockerfile), check the Go version in the vendor's `go.mod`,
   merge, run the workflow `image` on main with the new tag, and put the new digest into `deployment.yaml` and the chart's `krateo.io/images`
   (there without the tag). A security
   fix in Go or in the base image needs the same steps, with the next number at the end of the tag.
2. **Licence:** compare `LICENSE.txt` and `NOTICE.txt` with `files/third-party` in the chart.
3. **Definitions and webhooks:** download the new manifest and run `hack/update-vendor-files.py MANIFEST blueprints/vm-operator/chart
   --accept-new-manifest`. It stops at every kind or webhook it doesn't know. Put the manifest's new checksum into the script.
4. **Switches:** compare `pkg/config/env/env.go` and `pkg/config/default.go` between the two tags. A switch that is newly on can need a service that only
   VMware's platform has.
5. **Rights:** compare the `+kubebuilder:rbac` lines and the watches in `controllers/`.
6. **Fixed names:** the capabilities ConfigMap, the settings ConfigMap, the names `clitem-` and `vmi-`, the finalizer of `Zone`.
7. **Stored versions:** a definition version that the vendor drops must no longer be stored in any cluster before the update.
8. Run the whole test again, then a real vCenter.
