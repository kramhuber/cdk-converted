# CloudFormation to Pulumi Migration Guide

## Overview

This Pulumi program represents the infrastructure currently managed by the CloudFormation stack `EC2-Dev` in AWS region `us-west-2`. The stack was originally created using AWS CDK and contains the following resources:

## Resources Migrated

### VPC and Networking (9 resources)
- **VPC**: `vpc-0671c27f93368de7e` (10.0.0.0/16)
- **Internet Gateway**: `igw-01f28d42594e562df`
- **Public Subnets**:
  - Subnet 1: `subnet-03e07c317cd7e2231` (10.0.0.0/24, us-west-2a)
  - Subnet 2: `subnet-091d2746231063046` (10.0.1.0/24, us-west-2b)
- **Route Tables**:
  - Route Table 1: `rtb-0974165c8bcc63ed1` (for Subnet 1)
  - Route Table 2: `rtb-072fb80d92c92063d` (for Subnet 2)
- **Routes**: Internet routes for both route tables

### Security Groups (2 resources)
- **SSH Security Group**: `sg-05e6af5882ff9884d`
  - Allows SSH (port 22) from 0.0.0.0/0
- **EC2 Instance Security Group**: `sg-0a66b1852088a0281`
  - Default egress rules only

### Compute (1 resource)
- **EC2 Instance**: `i-0c2a217b42df6ed9d`
  - Type: m7g.large (ARM64)
  - AMI: ami-0a9e99f8d214ea170
  - Public IP: 35.88.186.192
  - Private IP: 10.0.0.241

### Storage (1 resource)
- **S3 Bucket**: `ec2-dev-ec2assetbucketc584b4ab-px44b2oii608`
  - CDK asset bucket with auto-delete enabled

### Lambda Functions (2 resources - CDK Custom Resources)
- **S3 Auto-Delete Lambda**: `EC2-Dev-CustomS3AutoDeleteObjectsCustomResourcePro-bFxr9MRf17sC`
- **Bucket Deployment Lambda**: `EC2-Dev-CustomCDKBucketDeployment8693BB64968944B69-hM4uetzBqS1Q`

**Note**: The Lambda functions are CDK custom resources. In Pulumi, these are typically not needed as Pulumi handles resource lifecycle management differently. The Pulumi program includes IAM roles for Lambda if you decide to recreate them, but they are not strictly necessary for the core infrastructure.

## Migration Steps

### 1. Set Up Pulumi Stack

```bash
# Initialize a new stack (e.g., 'dev')
pulumi stack init dev

# Configure AWS region
pulumi config set aws:region us-west-2

# Configure owner tag (optional, defaults to 'mark-neo')
pulumi config set owner mark-neo

# Set up ESC environment for AWS credentials
pulumi config env add neo-demo/aws-oidc/aws-dev
```

### 2. Install Dependencies

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Import Existing Resources

The Pulumi program is **already configured** with `import_` resource options for all existing CloudFormation resources. Simply run:

```bash
pulumi up
```

Pulumi will automatically:
1. Detect that resources need to be imported
2. Import each resource into Pulumi state
3. Show you a preview of the import operation
4. Ask for confirmation before proceeding

**All resources are configured with the correct import IDs**:
- VPC: `vpc-0671c27f93368de7e`
- Internet Gateway: `igw-01f28d42594e562df`
- Subnets: `subnet-03e07c317cd7e2231`, `subnet-091d2746231063046`
- Route Tables: `rtb-0974165c8bcc63ed1`, `rtb-072fb80d92c92063d`
- Security Groups: `sg-05e6af5882ff9884d`, `sg-0a66b1852088a0281`
- EC2 Instance: `i-0c2a217b42df6ed9d`
- S3 Bucket: `ec2-dev-ec2assetbucketc584b4ab-px44b2oii608`
- IAM Role: `EC2-Dev-EC2serverEc2Role6775A3D4-jsCQCjG9F7Wr`
- Instance Profile: `EC2-Dev-EC2InstanceInstanceProfile2CAA3051-V5vbSF5W3dvn`

#### Alternative: Manual Import (Optional)

If you prefer to import resources manually before running `pulumi up`, you can use the provided import script:

```bash
./import-resources.sh
```

However, this is **no longer necessary** since the program uses `import_` options.

### 4. Verify Import

After importing, run a preview to ensure no changes are detected:

```bash
pulumi preview
```

You should see a message indicating that all resources are up-to-date with no changes required.

### 5. Delete CloudFormation Stack (Optional)

Once you've successfully imported all resources into Pulumi and verified everything works:

1. **Important**: Remove the CloudFormation stack WITHOUT deleting resources:
   ```bash
   aws cloudformation delete-stack --stack-name EC2-Dev --retain-resources
   ```

2. Alternatively, manually remove the CloudFormation stack from the AWS Console, ensuring you select the option to retain resources.

## Configuration

The program uses the following configuration:

- `aws:region`: AWS region (should be set to `us-west-2`)
- `owner`: Owner tag for resources (defaults to `mark-neo`)

## Outputs

The program exports the following outputs:

- `vpc_id`: VPC ID
- `vpc_cidr`: VPC CIDR block
- `public_subnet_1_id`: Public subnet 1 ID
- `public_subnet_2_id`: Public subnet 2 ID
- `internet_gateway_id`: Internet Gateway ID
- `ssh_security_group_id`: SSH security group ID
- `ec2_instance_security_group_id`: EC2 instance security group ID
- `ec2_instance_id`: EC2 instance ID
- `ec2_instance_public_ip`: EC2 instance public IP
- `ec2_instance_private_ip`: EC2 instance private IP
- `asset_bucket_name`: S3 asset bucket name
- `asset_bucket_arn`: S3 asset bucket ARN

## Notes

1. **Lambda Functions**: The CDK custom resource Lambda functions are not included in the Pulumi program as they are typically not needed. Pulumi handles resource lifecycle management natively.

2. **IAM Roles**: The program creates new IAM roles for the EC2 instance. You may need to adjust permissions based on your specific requirements.

3. **Physical Names**: The Pulumi program uses auto-naming (no explicit physical names) to allow for easier updates and side-by-side deployments. During import, Pulumi will adopt the existing physical names.

4. **Tags**: All resources are tagged with `owner`, `managed-by: pulumi`, and `migrated-from: cloudformation-ec2-dev`.

5. **Route Table Associations**: These are explicitly managed in Pulumi, whereas CloudFormation may have created them implicitly.

## Troubleshooting

### Import Failures

If import fails for a resource, check:
- The resource ID is correct
- You have the necessary AWS permissions
- The resource exists in the correct region (us-west-2)

### Preview Shows Changes After Import

If `pulumi preview` shows changes after import:
- Review the differences carefully
- Some properties may not be importable (e.g., passwords, computed values)
- Adjust the Pulumi code to match the actual resource configuration

### CloudFormation Stack Deletion

If you need to keep the CloudFormation stack for reference:
- Do not delete the CloudFormation stack
- Pulumi and CloudFormation can coexist, but avoid making changes through CloudFormation

## Next Steps

After successful migration:

1. Set up CI/CD pipelines for Pulumi deployments
2. Review and adjust IAM permissions as needed
3. Consider adding additional Pulumi features:
   - Stack references for cross-stack dependencies
   - Component resources for reusable patterns
   - Policy as Code for compliance
4. Document any application-specific configuration or dependencies
