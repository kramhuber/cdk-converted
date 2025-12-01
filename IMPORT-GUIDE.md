# Import Guide - Automatic Resource Import

## Overview

This Pulumi program is configured to **automatically import** all existing CloudFormation resources when you run `pulumi up`. No manual import commands are needed!

## How It Works

Each resource in `__main__.py` includes an `import_` option with the physical resource ID:

```python
vpc = aws.ec2.Vpc(
    "main-vpc",
    cidr_block="10.0.0.0/16",
    # ... other properties ...
    opts=pulumi.ResourceOptions(
        import_="vpc-0671c27f93368de7e",  # <-- Automatic import
    ),
)
```

When you run `pulumi up`, Pulumi will:
1. Detect that the resource doesn't exist in state
2. See the `import_` option
3. Import the existing resource from AWS
4. Add it to Pulumi state without recreating it

## Resources Configured for Import

All 14 CloudFormation resources are pre-configured:

| Resource | Logical Name | Import ID |
|----------|-------------|-----------|
| VPC | main-vpc | vpc-0671c27f93368de7e |
| Internet Gateway | internet-gateway | igw-01f28d42594e562df |
| Subnet 1 | public-subnet-1 | subnet-03e07c317cd7e2231 |
| Subnet 2 | public-subnet-2 | subnet-091d2746231063046 |
| Route Table 1 | public-route-table-1 | rtb-0974165c8bcc63ed1 |
| Route Table 2 | public-route-table-2 | rtb-072fb80d92c92063d |
| Route 1 | public-route-1 | rtb-0974165c8bcc63ed1_0.0.0.0/0 |
| Route 2 | public-route-2 | rtb-072fb80d92c92063d_0.0.0.0/0 |
| RT Association 1 | route-table-association-1 | subnet-03e07c317cd7e2231/rtb-0974165c8bcc63ed1 |
| RT Association 2 | route-table-association-2 | subnet-091d2746231063046/rtb-072fb80d92c92063d |
| SSH Security Group | ssh-security-group | sg-05e6af5882ff9884d |
| EC2 Security Group | ec2-instance-security-group | sg-0a66b1852088a0281 |
| S3 Bucket | asset-bucket | ec2-dev-ec2assetbucketc584b4ab-px44b2oii608 |
| IAM Role | ec2-instance-role | EC2-Dev-EC2serverEc2Role6775A3D4-jsCQCjG9F7Wr |
| Instance Profile | ec2-instance-profile | EC2-Dev-EC2InstanceInstanceProfile2CAA3051-V5vbSF5W3dvn |
| EC2 Instance | ec2-instance | i-0c2a217b42df6ed9d |

## Step-by-Step Import Process

### 1. Initialize Stack

```bash
pulumi stack init dev
pulumi config set aws:region us-west-2
pulumi config env add neo-demo/aws-oidc/aws-dev
```

### 2. Install Dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Run Pulumi Up

```bash
pulumi up
```

You'll see output like:

```
Previewing update (dev)

View in Browser (Ctrl+O): https://app.pulumi.com/...

     Type                              Name                          Plan       Info
 +   pulumi:pulumi:Stack               ec2-cdk-migration-dev         create     
 =   ├─ aws:ec2:Vpc                    main-vpc                      import     [id=vpc-0671c27f93368de7e]
 =   ├─ aws:ec2:InternetGateway        internet-gateway              import     [id=igw-01f28d42594e562df]
 =   ├─ aws:ec2:Subnet                 public-subnet-1               import     [id=subnet-03e07c317cd7e2231]
 =   ├─ aws:ec2:Subnet                 public-subnet-2               import     [id=subnet-091d2746231063046]
 ...

Resources:
    + 1 to create
    = 14 to import
    16 changes
```

### 4. Confirm Import

Review the preview and type "yes" to proceed. Pulumi will import all resources.

### 5. Verify

After import completes, run:

```bash
pulumi preview
```

You should see "No changes required" or only minor tag updates.

## What Happens During Import

1. **No Downtime**: Resources continue running normally
2. **No Recreation**: Existing resources are adopted, not replaced
3. **State Updated**: Pulumi state is updated to track the resources
4. **Tags Added**: Management tags are added (owner, managed-by, migrated-from)

## After Import

Once imported, you can:

- **View State**: `pulumi stack output` to see exported values
- **Make Changes**: Edit `__main__.py` and run `pulumi up`
- **Preview Changes**: `pulumi preview` before applying
- **Manage Lifecycle**: Full Pulumi lifecycle management

## Removing Import Options (Optional)

After the first successful import, you can optionally remove the `import_` options from `__main__.py`:

```python
# Before (with import)
vpc = aws.ec2.Vpc(
    "main-vpc",
    cidr_block="10.0.0.0/16",
    opts=pulumi.ResourceOptions(
        import_="vpc-0671c27f93368de7e",
    ),
)

# After (import option removed)
vpc = aws.ec2.Vpc(
    "main-vpc",
    cidr_block="10.0.0.0/16",
)
```

This is optional - leaving the `import_` options doesn't cause any issues.

## Troubleshooting

### "Resource already exists in state"

**Cause**: Resource was already imported

**Solution**: This is fine! Continue with `pulumi up`. The import option will be ignored.

### "Resource not found"

**Cause**: The resource ID in the `import_` option doesn't match an existing AWS resource

**Solution**: 
1. Verify the resource exists in AWS
2. Check the resource ID is correct
3. Ensure you're in the right AWS region (us-west-2)

### "Import failed: property mismatch"

**Cause**: The properties in the Pulumi code don't match the actual resource

**Solution**: Update the resource properties in `__main__.py` to match the actual AWS resource configuration.

## Benefits of This Approach

1. **Simple**: Just run `pulumi up` - no manual import commands
2. **Declarative**: Import configuration is in code, not separate scripts
3. **Repeatable**: Can recreate the stack from scratch if needed
4. **Version Controlled**: Import IDs are tracked in source control
5. **Self-Documenting**: Clear which resources are imported and their IDs

## Alternative: Manual Import Script

If you prefer the traditional approach, you can still use:

```bash
./import-resources.sh
```

However, this is **not recommended** since the automatic import approach is simpler and more maintainable.

## Next Steps

After successful import:

1. Remove CloudFormation stack (optional): `aws cloudformation delete-stack --stack-name EC2-Dev --retain-resources`
2. Make infrastructure changes through Pulumi
3. Set up CI/CD for automated deployments
4. Add Pulumi Policy as Code for compliance

## References

- [Pulumi Import Documentation](https://www.pulumi.com/docs/using-pulumi/adopting-pulumi/import/)
- [Resource Options](https://www.pulumi.com/docs/concepts/options/)
- [AWS Provider](https://www.pulumi.com/registry/packages/aws/)
