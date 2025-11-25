"""Pulumi program to manage AWS infrastructure migrated from CDK"""

import pulumi
import pulumi_aws as aws

# VPC
vpc = aws.ec2.Vpc(
    "VPC",
    cidr_block="10.0.0.0/16",
    enable_dns_hostnames=True,
    enable_dns_support=True,
    tags={
        "Name": "EC2-Dev/VPC/VPC",
    },
    opts=pulumi.ResourceOptions(
        import_="vpc-0b47c4881fc5073e6",
    ),
)

# Internet Gateway
igw = aws.ec2.InternetGateway(
    "IGW",
    vpc_id=vpc.id,
    tags={
        "Name": "EC2-Dev/VPC/VPC",
        "aws:cloudformation:stack-name": "EC2-Dev",
        "aws:cloudformation:logical-id": "VPCIGWE1DD60CF",
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
    },
    opts=pulumi.ResourceOptions(
        import_="igw-0a0eca7ea2e7fbc2f",
    ),
)

# Public Subnet 1 (us-west-2a)
public_subnet_1 = aws.ec2.Subnet(
    "ServerPublicSubnet1",
    vpc_id=vpc.id,
    cidr_block="10.0.0.0/24",
    availability_zone="us-west-2a",
    map_public_ip_on_launch=True,
    tags={
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet1",
        "aws-cdk:subnet-name": "ServerPublic",
        "aws-cdk:subnet-type": "Public",
    },
    opts=pulumi.ResourceOptions(
        import_="subnet-0fd1e04c5dbf71ac3",
    ),
)

# Public Subnet 2 (us-west-2b)
public_subnet_2 = aws.ec2.Subnet(
    "ServerPublicSubnet2",
    vpc_id=vpc.id,
    cidr_block="10.0.1.0/24",
    availability_zone="us-west-2b",
    map_public_ip_on_launch=True,
    tags={
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet2",
        "aws-cdk:subnet-name": "ServerPublic",
        "aws-cdk:subnet-type": "Public",
    },
    opts=pulumi.ResourceOptions(
        import_="subnet-05799c042f3b96581",
    ),
)

# Route Table for Public Subnet 1
route_table_1 = aws.ec2.RouteTable(
    "ServerPublicSubnet1RouteTable",
    vpc_id=vpc.id,
    tags={
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet1",
    },
    opts=pulumi.ResourceOptions(
        import_="rtb-011077fa9f9097e90",
    ),
)

# Route Table for Public Subnet 2
route_table_2 = aws.ec2.RouteTable(
    "ServerPublicSubnet2RouteTable",
    vpc_id=vpc.id,
    tags={
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet2",
    },
    opts=pulumi.ResourceOptions(
        import_="rtb-04689cc8810d74d71",
    ),
)

# Route to Internet Gateway for Subnet 1
route_1 = aws.ec2.Route(
    "ServerPublicSubnet1DefaultRoute",
    route_table_id=route_table_1.id,
    destination_cidr_block="0.0.0.0/0",
    gateway_id=igw.id,
    opts=pulumi.ResourceOptions(
        import_="rtb-011077fa9f9097e90_0.0.0.0/0",
    ),
)

# Route to Internet Gateway for Subnet 2
route_2 = aws.ec2.Route(
    "ServerPublicSubnet2DefaultRoute",
    route_table_id=route_table_2.id,
    destination_cidr_block="0.0.0.0/0",
    gateway_id=igw.id,
    opts=pulumi.ResourceOptions(
        import_="rtb-04689cc8810d74d71_0.0.0.0/0",
    ),
)

# Route Table Association for Subnet 1
rta_1 = aws.ec2.RouteTableAssociation(
    "ServerPublicSubnet1RouteTableAssociation",
    subnet_id=public_subnet_1.id,
    route_table_id=route_table_1.id,
    opts=pulumi.ResourceOptions(
        import_="subnet-0fd1e04c5dbf71ac3/rtb-011077fa9f9097e90",
    ),
)

# Route Table Association for Subnet 2
rta_2 = aws.ec2.RouteTableAssociation(
    "ServerPublicSubnet2RouteTableAssociation",
    subnet_id=public_subnet_2.id,
    route_table_id=route_table_2.id,
    opts=pulumi.ResourceOptions(
        import_="subnet-05799c042f3b96581/rtb-04689cc8810d74d71",
    ),
)

# SSH Security Group
ssh_security_group = aws.ec2.SecurityGroup(
    "SSHSecurityGroup",
    vpc_id=vpc.id,
    description="Security Group for SSH",
    egress=[
        {
            "protocol": "-1",
            "from_port": 0,
            "to_port": 0,
            "cidr_blocks": ["0.0.0.0/0"],
            "description": "Allow all outbound traffic by default",
        }
    ],
    ingress=[
        {
            "protocol": "tcp",
            "from_port": 22,
            "to_port": 22,
            "cidr_blocks": ["0.0.0.0/0"],
            "description": "from 0.0.0.0/0:22",
        }
    ],
    opts=pulumi.ResourceOptions(
        import_="sg-041fd5ffe3dff1cbd",
    ),
)

# EC2 Instance Security Group
ec2_instance_security_group = aws.ec2.SecurityGroup(
    "ec2InstanceSecurityGroup",
    vpc_id=vpc.id,
    description="EC2-Dev/EC2/ec2InstanceSecurityGroup",
    egress=[
        {
            "protocol": "-1",
            "from_port": 0,
            "to_port": 0,
            "cidr_blocks": ["0.0.0.0/0"],
            "description": "Allow all outbound traffic by default",
        }
    ],
    opts=pulumi.ResourceOptions(
        import_="sg-011ab470a7eb4234f",
    ),
)

# IAM Role for EC2 Instance
server_role = aws.iam.Role(
    "serverEc2Role",
    assume_role_policy="""{
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {
                    "Service": "ec2.amazonaws.com"
                },
                "Action": "sts:AssumeRole"
            }
        ]
    }""",
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6",
    ),
)

# Inline Policy for Retention
retention_policy = aws.iam.RolePolicy(
    "serverEc2RoleRetentionPolicy",
    role=server_role.name,
    policy="""{
        "Version": "2012-10-17",
        "Statement": [
            {
                "Action": "logs:PutRetentionPolicy",
                "Resource": "*",
                "Effect": "Allow"
            }
        ]
    }""",
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6:RetentionPolicy",
    ),
)

# Managed Policy Attachments
ssm_policy_attachment = aws.iam.RolePolicyAttachment(
    "serverEc2RoleSSMPolicy",
    role=server_role.name,
    policy_arn="arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore",
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6/arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore",
    ),
)

cloudwatch_policy_attachment = aws.iam.RolePolicyAttachment(
    "serverEc2RoleCloudWatchPolicy",
    role=server_role.name,
    policy_arn="arn:aws:iam::aws:policy/CloudWatchAgentServerPolicy",
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6/arn:aws:iam::aws:policy/CloudWatchAgentServerPolicy",
    ),
)

# Instance Profile
instance_profile = aws.iam.InstanceProfile(
    "serverInstanceProfile",
    role=server_role.name,
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2InstanceInstanceProfile2CAA3051-xvtZubzupJkt",
    ),
)

# S3 Bucket for Assets
asset_bucket = aws.s3.Bucket(
    "assetBucket",
    opts=pulumi.ResourceOptions(
        import_="ec2-dev-ec2assetbucketc584b4ab-0v8rysgr8ray",
    ),
)

# S3 Bucket Policy
bucket_policy = aws.s3.BucketPolicy(
    "assetBucketPolicy",
    bucket=asset_bucket.id,
    policy="""{
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {
                    "AWS": "arn:aws:iam::616138583583:role/EC2-Dev-CustomS3AutoDeleteObjectsCustomResourceProv-8yUKg7WX8gRq"
                },
                "Action": [
                    "s3:PutBucketPolicy",
                    "s3:GetBucket*",
                    "s3:List*",
                    "s3:DeleteObject*"
                ],
                "Resource": [
                    "arn:aws:s3:::ec2-dev-ec2assetbucketc584b4ab-0v8rysgr8ray",
                    "arn:aws:s3:::ec2-dev-ec2assetbucketc584b4ab-0v8rysgr8ray/*"
                ]
            }
        ]
    }""",
    opts=pulumi.ResourceOptions(
        import_="ec2-dev-ec2assetbucketc584b4ab-0v8rysgr8ray",
    ),
)

# Inline Policy for S3 Access
s3_access_policy = aws.iam.RolePolicy(
    "serverEc2RoleDefaultPolicy",
    role=server_role.name,
    policy="""{
        "Version": "2012-10-17",
        "Statement": [
            {
                "Action": [
                    "s3:GetObject*",
                    "s3:GetBucket*",
                    "s3:List*",
                    "s3:DeleteObject*",
                    "s3:PutObject",
                    "s3:PutObjectLegalHold",
                    "s3:PutObjectRetention",
                    "s3:PutObjectTagging",
                    "s3:PutObjectVersionTagging",
                    "s3:Abort*"
                ],
                "Resource": [
                    "arn:aws:s3:::ec2-dev-ec2assetbucketc584b4ab-0v8rysgr8ray",
                    "arn:aws:s3:::ec2-dev-ec2assetbucketc584b4ab-0v8rysgr8ray/*"
                ],
                "Effect": "Allow"
            },
            {
                "Action": [
                    "cloudformation:DescribeStackResource",
                    "cloudformation:SignalResource"
                ],
                "Resource": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
                "Effect": "Allow"
            }
        ]
    }""",
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6:EC2serverEc2RoleDefaultPolicy34EE5F1D",
    ),
)

# EC2 Instance User Data
user_data_script = pulumi.Output.all(asset_bucket.bucket).apply(
    lambda args: f"""#!/bin/bash
yum update -y
curl -sL https://dl.yarnpkg.com/rpm/yarn.repo | sudo tee /etc/yum.repos.d/yarn.repo
curl -sL https://rpm.nodesource.com/setup_18.x | sudo -E bash - 
yum install -y amazon-cloudwatch-agent nodejs python3-pip zip unzip docker yarn
sudo systemctl enable docker
sudo systemctl start docker
mkdir -p /home/ec2-user/sample
aws s3 cp s3://{args[0]}/sample /home/ec2-user/sample --recursive"""
)

# EC2 Instance with full CloudFormation user data
instance = aws.ec2.Instance(
    "Instance",
    ami="ami-0a9e99f8d214ea170",
    instance_type="m7g.large",
    subnet_id=public_subnet_1.id,
    vpc_security_group_ids=[
        ec2_instance_security_group.id,
        ssh_security_group.id,
    ],
    iam_instance_profile=instance_profile.name,
    user_data="""#!/bin/bash
yum update -y
curl -sL https://dl.yarnpkg.com/rpm/yarn.repo | sudo tee /etc/yum.repos.d/yarn.repo
curl -sL https://rpm.nodesource.com/setup_18.x | sudo -E bash - 
yum install -y amazon-cloudwatch-agent nodejs python3-pip zip unzip docker yarn
sudo systemctl enable docker
sudo systemctl start docker
mkdir -p /home/ec2-user/sample
aws s3 cp s3://ec2-dev-ec2assetbucketc584b4ab-0v8rysgr8ray/sample /home/ec2-user/sample --recursive
# fingerprint: 82a1344255318546
(
  set +e
  /opt/aws/bin/cfn-init -v --region us-west-2 --stack EC2-Dev --resource EC2Instance1F00751Cff128eb4cc28a7f3 --url https://cloudformation.us-west-2.amazonaws.com --role EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6 -c default
  /opt/aws/bin/cfn-signal -e $? --region us-west-2 --stack EC2-Dev --resource EC2Instance1F00751Cff128eb4cc28a7f3 --url https://cloudformation.us-west-2.amazonaws.com --role EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6
  cat /var/log/cfn-init.log >&2
)""",
    tags={
        "Name": "EC2-Dev/EC2/Instance",
        "aws:cloudformation:stack-name": "EC2-Dev",
        "aws:cloudformation:logical-id": "EC2Instance1F00751Cff128eb4cc28a7f3",
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
    },
    opts=pulumi.ResourceOptions(
        import_="i-013da28c6ca719203",
    ),
)

# Exports
pulumi.export("vpc_id", vpc.id)
pulumi.export("public_subnet_1_id", public_subnet_1.id)
pulumi.export("public_subnet_2_id", public_subnet_2.id)
pulumi.export("instance_id", instance.id)
pulumi.export("instance_public_ip", instance.public_ip)
pulumi.export("instance_public_dns", instance.public_dns)
pulumi.export(
    "ssm_command",
    instance.id.apply(lambda id: f"aws ssm start-session --target {id}"),
)
pulumi.export(
    "ssh_command",
    instance.public_dns.apply(lambda dns: f"ssh ec2-user@{dns}"),
)
