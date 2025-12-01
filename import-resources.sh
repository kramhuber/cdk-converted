#!/bin/bash
# Script to import all CloudFormation EC2-Dev resources into Pulumi

set -e

echo "Starting resource import process..."
echo "This will import existing CloudFormation resources into Pulumi state."
echo ""

# VPC and Networking
echo "Importing VPC..."
pulumi import aws:ec2/vpc:Vpc main-vpc vpc-0671c27f93368de7e --yes

echo "Importing Internet Gateway..."
pulumi import aws:ec2/internetGateway:InternetGateway internet-gateway igw-01f28d42594e562df --yes

echo "Importing Subnets..."
pulumi import aws:ec2/subnet:Subnet public-subnet-1 subnet-03e07c317cd7e2231 --yes
pulumi import aws:ec2/subnet:Subnet public-subnet-2 subnet-091d2746231063046 --yes

echo "Importing Route Tables..."
pulumi import aws:ec2/routeTable:RouteTable public-route-table-1 rtb-0974165c8bcc63ed1 --yes
pulumi import aws:ec2/routeTable:RouteTable public-route-table-2 rtb-072fb80d92c92063d --yes

echo "Importing Routes..."
pulumi import aws:ec2/route:Route public-route-1 rtb-0974165c8bcc63ed1_0.0.0.0/0 --yes
pulumi import aws:ec2/route:Route public-route-2 rtb-072fb80d92c92063d_0.0.0.0/0 --yes

echo "Importing Route Table Associations..."
pulumi import aws:ec2/routeTableAssociation:RouteTableAssociation route-table-association-1 subnet-03e07c317cd7e2231/rtb-0974165c8bcc63ed1 --yes
pulumi import aws:ec2/routeTableAssociation:RouteTableAssociation route-table-association-2 subnet-091d2746231063046/rtb-072fb80d92c92063d --yes

# Security Groups
echo "Importing Security Groups..."
pulumi import aws:ec2/securityGroup:SecurityGroup ssh-security-group sg-05e6af5882ff9884d --yes
pulumi import aws:ec2/securityGroup:SecurityGroup ec2-instance-security-group sg-0a66b1852088a0281 --yes

# S3 Bucket
echo "Importing S3 Bucket..."
pulumi import aws:s3/bucket:Bucket asset-bucket ec2-dev-ec2assetbucketc584b4ab-px44b2oii608 --yes

# IAM Resources (Note: You'll need to find the actual IAM role/profile names from AWS)
echo "Importing IAM Instance Profile..."
echo "Note: You need to manually import IAM resources with their actual names"
echo "Example: pulumi import aws:iam/instanceProfile:InstanceProfile ec2-instance-profile <ACTUAL_PROFILE_NAME> --yes"

# EC2 Instance
echo "Importing EC2 Instance..."
pulumi import aws:ec2/instance:Instance ec2-instance i-0c2a217b42df6ed9d --yes

echo ""
echo "Import process complete!"
echo "Run 'pulumi preview' to verify all resources are correctly imported."
