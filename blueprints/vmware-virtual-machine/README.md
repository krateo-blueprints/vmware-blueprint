# VMware virtual machine

A Linux machine in your organisation's vCenter that you log in to with your SSH key.

**It uses community software outside VMware's own platform: we know of no vendor support for running it this way.** Level: alpha, not tested with a
real vCenter. Logging in and the address are among the things still open ([the list](../../docs/not-tested.md)).

## What must exist first

Your platform team has set up the blueprint [`vm-operator`](../vm-operator) and added your namespace to its list. These are the images it offers:

```
kubectl get clustervirtualmachineimages.v1alpha5.vmoperator.vmware.com
```

Leave out `vmi-` when you enter the name.

## What you choose

| Field | Meaning | Can it change? |
|---|---|---|
| Image | one of the images your platform team offers | no |
| SSH public key | the public half of your key | only on the machine itself |
| Size | small: 2 processors, 2 GiB. medium: 2 and 8 GiB. large: 4 and 16 GiB | yes, while the machine is off |
| Disk | 10 to 2000 GiB, at least as large as the image's own disk | it can grow while the machine is off, never shrink |
| Switched on | off shuts the machine down; after five minutes without success its power is cut | yes |

## Finding the address and logging in

Replace `my-machine` with the name of your order and `my-namespace` with your namespace:

```
kubectl -n my-namespace get virtualmachines.v1alpha5.vmoperator.vmware.com -l krateo.io/composition-name=my-machine \
  -o custom-columns='NAME:.metadata.name,POWER:.status.powerState,ADDRESS:.status.network.primaryIP4'
ssh vmadmin@ADDRESS
```

`vmadmin` may use `sudo` without a password. Nobody can log in with a password. The address comes from DHCP and appears when VMware Tools in the
machine report it. Your order is Ready once the machine has started and set itself up: cloud-init then reports it through VMware Tools. An image
without cloud-init or VMware Tools never becomes Ready.

## Changing size or disk

1. Set **Switched on** to off and wait until the command above shows `PoweredOff`.
2. Enter the new size or disk and set **Switched on** to on.

Before that the change is refused and nothing happens to the machine. A larger disk needs a larger file system too: cloud-init usually takes care of it at
the next start.

## What it costs and what deleting destroys

The machine uses processors, memory and storage of your organisation's servers, and the disk also while it is off. **Deleting the order deletes the
machine and its disk for good. There is no backup.**

## Names

In vCenter the machine is called like your order, with two endings. The last one differs per namespace, so two orders with the same name in two namespaces
are two machines, and deleting one leaves the other alone.
