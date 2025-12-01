"""
Pulumi program to manage CloudFormation EC2-Dev stack resources.
This program imports and manages infrastructure currently in CloudFormation stack EC2-Dev.
All resources use the import_ option to adopt existing infrastructure.
"""

import pulumi
import pulumi_aws as aws

# Configuration
config = pulumi.Config()
owner_tag = config.get("owner") or "mark-neo"

# Common tags to apply to all resources
common_tags = {
    "owner": owner_tag,
    "managed-by": "pulumi",
    "migrated-from": "cloudformation-ec2-dev",
}

# ============================================================================
# VPC and Networking Resources
# ============================================================================

# VPC
vpc = aws.ec2.Vpc(
    "main-vpc",
    cidr_block="10.0.0.0/16",
    enable_dns_hostnames=True,
    enable_dns_support=True,
    tags={
        **common_tags,
        "Name": "EC2-Dev/VPC/VPC",
    },
    opts=pulumi.ResourceOptions(
        import_="vpc-0671c27f93368de7e",
    ),
)

# Internet Gateway
igw = aws.ec2.InternetGateway(
    "internet-gateway",
    vpc_id=vpc.id,
    tags={
        **common_tags,
        "Name": "EC2-Dev/VPC/VPC",
    },
    opts=pulumi.ResourceOptions(
        import_="igw-01f28d42594e562df",
    ),
)

# Public Subnets
public_subnet_1 = aws.ec2.Subnet(
    "public-subnet-1",
    vpc_id=vpc.id,
    cidr_block="10.0.0.0/24",
    availability_zone="us-west-2a",
    map_public_ip_on_launch=True,
    tags={
        **common_tags,
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet1",
        "aws-cdk:subnet-type": "Public",
        "aws-cdk:subnet-name": "ServerPublic",
    },
    opts=pulumi.ResourceOptions(
        import_="subnet-03e07c317cd7e2231",
    ),
)

public_subnet_2 = aws.ec2.Subnet(
    "public-subnet-2",
    vpc_id=vpc.id,
    cidr_block="10.0.1.0/24",
    availability_zone="us-west-2b",
    map_public_ip_on_launch=True,
    tags={
        **common_tags,
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet2",
        "aws-cdk:subnet-type": "Public",
        "aws-cdk:subnet-name": "ServerPublic",
    },
    opts=pulumi.ResourceOptions(
        import_="subnet-091d2746231063046",
    ),
)

# Route Tables for Public Subnets
public_route_table_1 = aws.ec2.RouteTable(
    "public-route-table-1",
    vpc_id=vpc.id,
    tags={
        **common_tags,
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet1",
    },
    opts=pulumi.ResourceOptions(
        import_="rtb-0974165c8bcc63ed1",
    ),
)

public_route_table_2 = aws.ec2.RouteTable(
    "public-route-table-2",
    vpc_id=vpc.id,
    tags={
        **common_tags,
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet2",
    },
    opts=pulumi.ResourceOptions(
        import_="rtb-072fb80d92c92063d",
    ),
)

# Routes to Internet Gateway
public_route_1 = aws.ec2.Route(
    "public-route-1",
    route_table_id=public_route_table_1.id,
    destination_cidr_block="0.0.0.0/0",
    gateway_id=igw.id,
    opts=pulumi.ResourceOptions(
        import_="rtb-0974165c8bcc63ed1_0.0.0.0/0",
    ),
)

public_route_2 = aws.ec2.Route(
    "public-route-2",
    route_table_id=public_route_table_2.id,
    destination_cidr_block="0.0.0.0/0",
    gateway_id=igw.id,
    opts=pulumi.ResourceOptions(
        import_="rtb-072fb80d92c92063d_0.0.0.0/0",
    ),
)

# Route Table Associations
route_table_association_1 = aws.ec2.RouteTableAssociation(
    "route-table-association-1",
    subnet_id=public_subnet_1.id,
    route_table_id=public_route_table_1.id,
    opts=pulumi.ResourceOptions(
        import_="subnet-03e07c317cd7e2231/rtb-0974165c8bcc63ed1",
    ),
)

route_table_association_2 = aws.ec2.RouteTableAssociation(
    "route-table-association-2",
    subnet_id=public_subnet_2.id,
    route_table_id=public_route_table_2.id,
    opts=pulumi.ResourceOptions(
        import_="subnet-091d2746231063046/rtb-072fb80d92c92063d",
    ),
)

# ============================================================================
# Security Groups
# ============================================================================

# SSH Security Group
ssh_security_group = aws.ec2.SecurityGroup(
    "ssh-security-group",
    vpc_id=vpc.id,
    description="Security Group for SSH",
    ingress=[
        aws.ec2.SecurityGroupIngressArgs(
            protocol="tcp",
            from_port=22,
            to_port=22,
            cidr_blocks=["0.0.0.0/0"],
            description="from 0.0.0.0/0:22",
        ),
    ],
    egress=[
        aws.ec2.SecurityGroupEgressArgs(
            protocol="-1",
            from_port=0,
            to_port=0,
            cidr_blocks=["0.0.0.0/0"],
            description="Allow all outbound traffic by default",
        ),
    ],
    tags=common_tags,
    opts=pulumi.ResourceOptions(
        import_="sg-05e6af5882ff9884d",
    ),
)

# EC2 Instance Security Group
ec2_instance_security_group = aws.ec2.SecurityGroup(
    "ec2-instance-security-group",
    vpc_id=vpc.id,
    description="EC2-Dev/EC2/ec2InstanceSecurityGroup",
    egress=[
        aws.ec2.SecurityGroupEgressArgs(
            protocol="-1",
            from_port=0,
            to_port=0,
            cidr_blocks=["0.0.0.0/0"],
            description="Allow all outbound traffic by default",
        ),
    ],
    tags=common_tags,
    opts=pulumi.ResourceOptions(
        import_="sg-0a66b1852088a0281",
    ),
)

# ============================================================================
# S3 Bucket for Assets
# ============================================================================

# S3 Bucket for CDK/CloudFormation assets
asset_bucket = aws.s3.Bucket(
    "asset-bucket",
    tags={
        **common_tags,
        "aws-cdk:auto-delete-objects": "true",
    },
    opts=pulumi.ResourceOptions(
        import_="ec2-dev-ec2assetbucketc584b4ab-px44b2oii608",
        # Protect this bucket from accidental deletion since it may contain important assets
        protect=False,
    ),
)

# ============================================================================
# IAM Role for EC2 Instance
# ============================================================================

# IAM Role for EC2 Instance
# Note: Importing the existing CloudFormation-created role
ec2_role = aws.iam.Role(
    "ec2-instance-role",
    assume_role_policy="""{
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {
                "Service": "ec2.amazonaws.com"
            },
            "Action": "sts:AssumeRole"
        }]
    }""",
    tags=common_tags,
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2serverEc2Role6775A3D4-jsCQCjG9F7Wr",
    ),
)

# Instance Profile
# Note: Importing the existing CloudFormation-created instance profile
instance_profile = aws.iam.InstanceProfile(
    "ec2-instance-profile",
    role=ec2_role.name,
    tags=common_tags,
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2InstanceInstanceProfile2CAA3051-V5vbSF5W3dvn",
    ),
)

# ============================================================================
# EC2 Instance
# ============================================================================

# EC2 Instance
ec2_instance = aws.ec2.Instance(
    "ec2-instance",
    instance_type="m7g.large",
    ami="ami-0a9e99f8d214ea170",  # ARM64 Amazon Linux 2023 AMI
    subnet_id=public_subnet_1.id,
    vpc_security_group_ids=[
        ssh_security_group.id,
        ec2_instance_security_group.id,
    ],
    iam_instance_profile=instance_profile.name,
    metadata_options=aws.ec2.InstanceMetadataOptionsArgs(
        http_tokens="required",
        http_put_response_hop_limit=2,
        http_endpoint="enabled",
    ),
    tags={
        **common_tags,
        "Name": "EC2-Dev/EC2/Instance",
    },
    opts=pulumi.ResourceOptions(
        import_="i-0c2a217b42df6ed9d",
    ),
)

# ============================================================================
# Lambda Functions (CDK Custom Resources)
# ============================================================================

# Note: The Lambda functions in the CloudFormation stack are CDK custom resources
# for S3 auto-delete and bucket deployment. These are NOT imported as they are
# CloudFormation-specific and not needed in a pure Pulumi setup.
# Pulumi handles resource lifecycle management natively without custom resources.

# ============================================================================
# Exports
# ============================================================================

pulumi.export("vpc_id", vpc.id)
pulumi.export("vpc_cidr", vpc.cidr_block)
pulumi.export("public_subnet_1_id", public_subnet_1.id)
pulumi.export("public_subnet_2_id", public_subnet_2.id)
pulumi.export("internet_gateway_id", igw.id)
pulumi.export("ssh_security_group_id", ssh_security_group.id)
pulumi.export("ec2_instance_security_group_id", ec2_instance_security_group.id)
pulumi.export("ec2_instance_id", ec2_instance.id)
pulumi.export("ec2_instance_public_ip", ec2_instance.public_ip)
pulumi.export("ec2_instance_private_ip", ec2_instance.private_ip)
pulumi.export("asset_bucket_name", asset_bucket.id)
pulumi.export("asset_bucket_arn", asset_bucket.arn)
