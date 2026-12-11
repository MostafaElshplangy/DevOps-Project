# Terraform – Adopt Existing NovaCart EC2

This configuration is for **adopting the existing production resources**, not
creating a replacement server.

## Discovered resources

- Region: `us-east-1`
- EC2: `i-07e8fed3fc80b6911` (`t2.medium`, AMI `ami-02fffd5f990bcc920`)
- VPC: `vpc-00f3fdc90465bb61f` (`10.0.0.0/16`)
- Subnet: `subnet-0cb4e3531880dc320` (`10.0.16.0/20`, `us-east-1b`)
- Security Group: `sg-09e48968c94d56b63`
- Internet Gateway: `igw-0fb3ecbb161f5098f`
- Public route table: `rtb-0c3e91f1da581bf58`
- Root EBS: `vol-09cc58cb1a353c3b8` (20 GiB gp3, unencrypted)
- Primary ENI: `eni-09b24a4227dcaf7b1`
- Current public IPv4: `52.91.46.137` (not an Elastic IP)

The root EBS volume and primary ENI are intentionally not separate Terraform
resources here; they are attached to and represented by the EC2 instance.

## Safety model

The first adoption uses Terraform import blocks (Terraform >= 1.5).
Every resource has `prevent_destroy = true` and `ignore_changes = all`.
This deliberately freezes configuration management during initial adoption:
Terraform can record and refresh the existing objects without proposing
configuration changes. It is a staged starting point, not the final desired
state for ongoing changes.

Do not remove `ignore_changes` until each resource has been reviewed against
live AWS settings. Do not add an Elastic IP during adoption: the current public
IP is an auto-assigned address and changing network attachment can change it.
Do not manage the root EBS volume separately or change
`delete_on_termination` during this first pass.

## Commands

Run from this directory with an AWS identity authorized to read and import the
listed resources:

```bash
terraform version
aws sts get-caller-identity
terraform init
terraform fmt -check
terraform validate
terraform plan -out=adoption.tfplan
terraform show adoption.tfplan
```

**Stop after reviewing the plan.** Do not run `terraform apply` until the
plan is confirmed to contain only the expected imports and no create, update,
replace, or destroy actions. Applying import blocks changes Terraform state;
it is not an infrastructure deployment, but it is still a production
management change and must be explicitly approved.

## State handling

The default backend is local for this initial review. Treat `terraform.tfstate`
as sensitive: do not commit it, paste it into chat, or expose it in CI logs.
Before team/CI use, provision a private, encrypted, versioned S3 state bucket
and a supported state-locking mechanism, then migrate state deliberately.
Do not invent a bucket name or configure a remote backend until it exists and
its access policy is verified.

## Known follow-up checks

- Confirm all route-table associations, including the second subnet currently
  associated with the public route table.
- Confirm VPC DNS attributes and subnet public-IP settings.
- Review security-group ingress: SSH (22) and ICMP currently allow
  `0.0.0.0/0`; do not silently change these during adoption.
- Check EC2 termination protection and stop protection; both were reported
  disabled.
- Confirm backup/snapshot policy and the operational recovery procedure.
