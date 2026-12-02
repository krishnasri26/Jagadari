import log
from machine import I2C
import utime
import ujson
import urandom

PROJECT_NAME = "QuecPython_EZO_EC"
PROJECT_VERSION = "1.0.2"

log.basicConfig(level=log.INFO)
i2c_log = log.getLogger("EZO_EC")

# Constants
EC_ADDRESS = 0x64
TEMP_VALUE = 50
READ_INTERVAL = 5

# Initialize I2C
i2c = I2C(I2C.I2C0, I2C.STANDARD_MODE)

def send_command(command_str):
    try:
        # Build command as a clean bytearray with null terminator
        command_bytes = bytearray(command_str.encode('ascii'))
        command_bytes.append(0x00)

        # Use empty bytearray instead of None for mem_addr
        res = i2c.write(EC_ADDRESS, bytearray(), 0, command_bytes, len(command_bytes))
        # i2c_log.info("Sent command: {} (result: {})".format(command_str, res))
        return True
    except Exception as e:
        # i2c_log.error("Failed to send command '{}': {}".format(command_str, e))
        return False


def send_temperature_compensation(temp_celsius):
    temp_cmd = "T,{:.2f}".format(temp_celsius)
    if send_command(temp_cmd):
        utime.sleep_ms(300)


def get_ec_json():
    result = {
        # "status": "error",
        "ec_mS": None,
    }

    send_temperature_compensation(TEMP_VALUE)
    if not send_command("R"):
        return ujson.dumps(result)

    utime.sleep_ms(570)
    try:
        read_buf = bytearray(32)
        res = i2c.read(EC_ADDRESS, bytearray(), 0, read_buf, 32, 0)

        code = read_buf[0]
        ec_data_str = read_buf[1:].decode('ascii').strip('\x00')

        if code == 1:
            ec_uS = float(ec_data_str)
            ec_mS = ec_uS / 100.0
            ec_data = "{:.2f}".format(ec_mS)
            # result["status"] = "success"
            result["ec_mS"] = ec_data
        else:
            result["status"] = "sensor_error_{}".format(code)
    except Exception as e:
        result["status"] = "exception"
        result["error"] = str(e)

    data = ujson.dumps(result)
    return data

# def get_ec_json():
#     result = {
#         "ec_mS": None,
#     }
#     try:
#
#         ec_data = round(urandom.uniform(65, 117), 2)
#         result["ec_mS"] = ec_data
#     except Exception as e:
#         result["status"] = "exception"
#
#     data = ujson.dumps(result)
#     return data



if __name__ == '__main__':
    i2c_log.info("Reading EC as JSON...")
    while True:
        json_result = get_ec_json()
        print(json_result)
        utime.sleep(READ_INTERVAL)