#!/usr/bin/env python3
import time
import rclpy
from rclpy.node import Node
from mavros_msgs.srv import CommandBool, CommandTOL, SetMode


class F450TakeoffNode(Node):
    def __init__(self):
        super().__init__('f450_takeoff_node')
        self.mode_cli = self.create_client(SetMode, '/mavros/set_mode')
        self.arm_cli = self.create_client(CommandBool, '/mavros/cmd/arming')
        self.takeoff_cli = self.create_client(CommandTOL, '/mavros/cmd/takeoff')

        self.get_logger().info('Waiting for MAVROS services...')
        self.mode_cli.wait_for_service()
        self.arm_cli.wait_for_service()
        self.takeoff_cli.wait_for_service()
        self.get_logger().info('MAVROS services ready.')

    def call_service(self, client, req):
        future = client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        return future.result()

    def run_mission(self):
        # 1. Switch to GUIDED mode
        mode_req = SetMode.Request(custom_mode='GUIDED')
        res = self.call_service(self.mode_cli, mode_req)
        self.get_logger().info(f'Set GUIDED mode: {res.mode_sent}')
        time.sleep(1.0)

        # 2. Arm throttle
        arm_req = CommandBool.Request(value=True)
        res = self.call_service(self.arm_cli, arm_req)
        self.get_logger().info(f'Arming motors: {res.success}')
        if not res.success:
            self.get_logger().error('Arming failed. Check EKF/GPS readiness in SITL.')
            return
        time.sleep(2.0)

        # 3. Take off to 5 meters
        takeoff_req = CommandTOL.Request(altitude=5.0)
        res = self.call_service(self.takeoff_cli, takeoff_req)
        self.get_logger().info(f'Takeoff to 5m: {res.success}')

        # 4. Hover for 8 seconds
        self.get_logger().info('Hovering for 8 seconds...')
        time.sleep(8.0)

        # 5. Switch to LAND mode
        land_req = SetMode.Request(custom_mode='LAND')
        res = self.call_service(self.mode_cli, land_req)
        self.get_logger().info(f'Landing initiated: {res.mode_sent}')


def main():
    rclpy.init()
    node = F450TakeoffNode()
    node.run_mission()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
