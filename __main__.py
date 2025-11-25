"""CDK to Pulumi Migration - EC2 Development Environment"""

import pulumi
import pulumi_aws as aws

# Configure AWS Provider with no default tags
aws_provider = aws.Provider(
    "aws-provider",
    region="us-west-2",
    default_tags=aws.ProviderDefaultTagsArgs(tags={}),
)

# VPC with 10.0.0.0/16 CIDR
vpc = aws.ec2.Vpc(
    "VPC",
    cidr_block="10.0.0.0/16",
    enable_dns_hostnames=True,
    enable_dns_support=True,
    tags={
        "Name": "EC2-Dev/VPC/VPC",
        "aws:cloudformation:stack-name": "EC2-Dev",
        "aws:cloudformation:logical-id": "VPC61AD6880",
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
    },
    opts=pulumi.ResourceOptions(
        import_="vpc-0b47c4881fc5073e6",
        provider=aws_provider,
    ),
)

# Internet Gateway
igw = aws.ec2.InternetGateway(
    "VPCIGW",
    vpc_id=vpc.id,
    tags={
        "aws:cloudformation:logical-id": "VPCIGWE1DD60CF",
        "aws:cloudformation:stack-name": "EC2-Dev",
        "Name": "EC2-Dev/VPC/VPC",
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
    },
    opts=pulumi.ResourceOptions(import_="igw-0a0eca7ea2e7fbc2f"),
)

# Public Subnet 1 (us-west-2a)
subnet1 = aws.ec2.Subnet(
    "VPCServerPublicSubnet1",
    vpc_id=vpc.id,
    cidr_block="10.0.0.0/24",
    availability_zone="us-west-2a",
    map_public_ip_on_launch=True,
    tags={
        "aws-cdk:subnet-type": "Public",
        "aws:cloudformation:stack-name": "EC2-Dev",
        "aws:cloudformation:logical-id": "VPCServerPublicSubnet1SubnetF3987995",
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet1",
        "aws-cdk:subnet-name": "ServerPublic",
    },
    opts=pulumi.ResourceOptions(import_="subnet-0fd1e04c5dbf71ac3"),
)

# Public Subnet 2 (us-west-2b)
subnet2 = aws.ec2.Subnet(
    "VPCServerPublicSubnet2",
    vpc_id=vpc.id,
    cidr_block="10.0.1.0/24",
    availability_zone="us-west-2b",
    map_public_ip_on_launch=True,
    tags={
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet2",
        "aws-cdk:subnet-name": "ServerPublic",
        "aws:cloudformation:logical-id": "VPCServerPublicSubnet2SubnetDB508B90",
        "aws-cdk:subnet-type": "Public",
        "aws:cloudformation:stack-name": "EC2-Dev",
    },
    opts=pulumi.ResourceOptions(import_="subnet-05799c042f3b96581"),
)

# Route Table for Subnet 1
route_table1 = aws.ec2.RouteTable(
    "VPCServerPublicSubnet1RouteTable",
    vpc_id=vpc.id,
    tags={
        "aws:cloudformation:stack-name": "EC2-Dev",
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet1",
        "aws:cloudformation:logical-id": "VPCServerPublicSubnet1RouteTable140320E2",
    },
    opts=pulumi.ResourceOptions(import_="rtb-011077fa9f9097e90"),
)

# Route Table for Subnet 2
route_table2 = aws.ec2.RouteTable(
    "VPCServerPublicSubnet2RouteTable",
    vpc_id=vpc.id,
    tags={
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
        "aws:cloudformation:logical-id": "VPCServerPublicSubnet2RouteTableD6971BF3",
        "aws:cloudformation:stack-name": "EC2-Dev",
        "Name": "EC2-Dev/VPC/VPC/ServerPublicSubnet2",
    },
    opts=pulumi.ResourceOptions(import_="rtb-04689cc8810d74d71"),
)

# Route to Internet Gateway for Subnet 1
route1 = aws.ec2.Route(
    "VPCServerPublicSubnet1DefaultRoute",
    route_table_id=route_table1.id,
    destination_cidr_block="0.0.0.0/0",
    gateway_id=igw.id,
    opts=pulumi.ResourceOptions(import_="rtb-011077fa9f9097e90_0.0.0.0/0"),
)

# Route to Internet Gateway for Subnet 2
route2 = aws.ec2.Route(
    "VPCServerPublicSubnet2DefaultRoute",
    route_table_id=route_table2.id,
    destination_cidr_block="0.0.0.0/0",
    gateway_id=igw.id,
    opts=pulumi.ResourceOptions(import_="rtb-04689cc8810d74d71_0.0.0.0/0"),
)

# Route Table Association for Subnet 1
rta1 = aws.ec2.RouteTableAssociation(
    "VPCServerPublicSubnet1RouteTableAssociation",
    subnet_id=subnet1.id,
    route_table_id=route_table1.id,
    opts=pulumi.ResourceOptions(
        import_="subnet-0fd1e04c5dbf71ac3/rtb-011077fa9f9097e90"
    ),
)

# Route Table Association for Subnet 2
rta2 = aws.ec2.RouteTableAssociation(
    "VPCServerPublicSubnet2RouteTableAssociation",
    subnet_id=subnet2.id,
    route_table_id=route_table2.id,
    opts=pulumi.ResourceOptions(
        import_="subnet-05799c042f3b96581/rtb-04689cc8810d74d71"
    ),
)

# SSH Security Group
ssh_sg = aws.ec2.SecurityGroup(
    "VPCSSHSecurityGroup",
    vpc_id=vpc.id,
    description="Security Group for SSH",
    tags={
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
        "aws:cloudformation:stack-name": "EC2-Dev",
        "aws:cloudformation:logical-id": "VPCSSHSecurityGroup0495A24F",
    },
    opts=pulumi.ResourceOptions(import_="sg-041fd5ffe3dff1cbd"),
)

# SSH Security Group Ingress Rule
ssh_sg_ingress = aws.ec2.SecurityGroupRule(
    "VPCSSHSecurityGroupIngress",
    type="ingress",
    security_group_id=ssh_sg.id,
    protocol="tcp",
    from_port=22,
    to_port=22,
    cidr_blocks=["0.0.0.0/0"],
    description="from 0.0.0.0/0:22",
    opts=pulumi.ResourceOptions(
        import_="sg-041fd5ffe3dff1cbd_ingress_tcp_22_22_0.0.0.0/0"
    ),
)

# SSH Security Group Egress Rule
ssh_sg_egress = aws.ec2.SecurityGroupRule(
    "VPCSSHSecurityGroupEgress",
    type="egress",
    security_group_id=ssh_sg.id,
    protocol="-1",
    from_port=0,
    to_port=0,
    cidr_blocks=["0.0.0.0/0"],
    description="Allow all outbound traffic by default",
    opts=pulumi.ResourceOptions(
        import_="sg-041fd5ffe3dff1cbd_egress_all_0_0_0.0.0.0/0"
    ),
)

# EC2 Instance Security Group
ec2_sg = aws.ec2.SecurityGroup(
    "EC2ec2InstanceSecurityGroup",
    vpc_id=vpc.id,
    description="EC2-Dev/EC2/ec2InstanceSecurityGroup",
    tags={
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
        "aws:cloudformation:logical-id": "EC2ec2InstanceSecurityGroupD268D496",
        "aws:cloudformation:stack-name": "EC2-Dev",
    },
    opts=pulumi.ResourceOptions(import_="sg-011ab470a7eb4234f"),
)

# EC2 Instance Security Group Egress Rule
ec2_sg_egress = aws.ec2.SecurityGroupRule(
    "EC2ec2InstanceSecurityGroupEgress",
    type="egress",
    security_group_id=ec2_sg.id,
    protocol="-1",
    from_port=0,
    to_port=0,
    cidr_blocks=["0.0.0.0/0"],
    description="Allow all outbound traffic by default",
    opts=pulumi.ResourceOptions(
        import_="sg-011ab470a7eb4234f_egress_all_0_0_0.0.0.0/0"
    ),
)

# IAM Role for EC2 Instance
ec2_role = aws.iam.Role(
    "EC2serverEc2Role",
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
        import_="EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6"
    ),
)

# Inline Policy: RetentionPolicy
retention_policy = aws.iam.RolePolicy(
    "EC2serverEc2RoleRetentionPolicy",
    role=ec2_role.name,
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
        import_="EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6:RetentionPolicy"
    ),
)

# Inline Policy: EC2serverEc2RoleDefaultPolicy
default_policy = aws.iam.RolePolicy(
    "EC2serverEc2RoleDefaultPolicy",
    role=ec2_role.name,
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
    }
  ]
}""",
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6:EC2serverEc2RoleDefaultPolicy34EE5F1D"
    ),
)

# Attach AWS Managed Policy: AmazonSSMManagedInstanceCore
ssm_policy_attachment = aws.iam.RolePolicyAttachment(
    "EC2serverEc2RoleSSMPolicy",
    role=ec2_role.name,
    policy_arn="arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore",
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6/arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
    ),
)

# Attach AWS Managed Policy: CloudWatchAgentServerPolicy
cloudwatch_policy_attachment = aws.iam.RolePolicyAttachment(
    "EC2serverEc2RoleCloudWatchPolicy",
    role=ec2_role.name,
    policy_arn="arn:aws:iam::aws:policy/CloudWatchAgentServerPolicy",
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2serverEc2Role6775A3D4-6kxV4lkZWke6/arn:aws:iam::aws:policy/CloudWatchAgentServerPolicy"
    ),
)

# IAM Instance Profile
instance_profile = aws.iam.InstanceProfile(
    "EC2InstanceInstanceProfile",
    role=ec2_role.name,
    opts=pulumi.ResourceOptions(
        import_="EC2-Dev-EC2InstanceInstanceProfile2CAA3051-xvtZubzupJkt"
    ),
)

# S3 Bucket for EC2 Assets
asset_bucket = aws.s3.Bucket(
    "EC2assetBucket",
    bucket="ec2-dev-ec2assetbucketc584b4ab-0v8rysgr8ray",
    tags={
        "aws:cloudformation:stack-name": "EC2-Dev",
        "aws:cloudformation:logical-id": "EC2assetBucketC584B4AB",
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
        "aws-cdk:cr-owned:6bed3ded": "true",
        "aws-cdk:auto-delete-objects": "true",
    },
    opts=pulumi.ResourceOptions(import_="ec2-dev-ec2assetbucketc584b4ab-0v8rysgr8ray"),
)

# S3 Bucket Public Access Block
bucket_public_access_block = aws.s3.BucketPublicAccessBlock(
    "EC2assetBucketPublicAccessBlock",
    bucket=asset_bucket.id,
    block_public_acls=True,
    block_public_policy=True,
    ignore_public_acls=True,
    restrict_public_buckets=True,
    opts=pulumi.ResourceOptions(import_="ec2-dev-ec2assetbucketc584b4ab-0v8rysgr8ray"),
)

# EC2 Instance
instance = aws.ec2.Instance(
    "EC2Instance",
    ami="ami-0a9e99f8d214ea170",
    instance_type="m7g.large",
    subnet_id=subnet1.id,
    vpc_security_group_ids=[ec2_sg.id, ssh_sg.id],
    iam_instance_profile=instance_profile.name,
    user_data="#!/bin/bash",
    tags={
        "Name": "EC2-Dev/EC2/Instance",
        "aws:cloudformation:stack-name": "EC2-Dev",
        "aws:cloudformation:logical-id": "EC2Instance1F00751C",
        "aws:cloudformation:stack-id": "arn:aws:cloudformation:us-west-2:616138583583:stack/EC2-Dev/b3636610-ca47-11f0-8941-0652907bfba9",
    },
    opts=pulumi.ResourceOptions(import_="i-070ed858d9b16833a"),
)

# Export outputs
pulumi.export("instance_id", instance.id)
pulumi.export("instance_public_ip", instance.public_ip)
pulumi.export("instance_public_dns", instance.public_dns)
pulumi.export(
    "ssm_command", instance.id.apply(lambda id: f"aws ssm start-session --target {id}")
)
pulumi.export(
    "ssh_command", instance.public_dns.apply(lambda dns: f"ssh ec2-user@{dns}")
)
