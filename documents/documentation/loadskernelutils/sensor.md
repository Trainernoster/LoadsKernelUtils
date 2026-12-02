# Dokumentation Sensor Logic

## General information of Modifications:
| Target file/files                 | Modified functions | Added functions         |
|-----------------------------------|--------------------|-------------------------|
| ./loadskernel/equations/common.py | get_sensor_onflow  | get_sensor_rigidflow    |
|                                   |                    | get_sensor_flexibleflow |
|                                   |                    | get_sensor_gustflow     |

## ./loadskernel/equations/common.py get_sensor_onflow()
The get_senosr_onflow() function still returns the corrected flow field at the sensor's location.
Therefor, the original logic was seperated into three independent steps:
- The rigid flow calculation
- The additional flexible flow calculation
- The gust flow calculation

This seperation of intermediate calculation steps into independent function allows a more flexible sensor data extractions for custom applications while maintaining the original logic.

```python
def get_sensor_onflow(self, i_sensor, X, Vtas, Uf, dUf_dt):
    # Returns the real wind field at sensor position
    u, v, w = self.get_sensor_rigidflow(i_sensor, X)
    _, vf, wf = self.get_sensor_flexibleflow(i_sensor, X, Uf, dUf_dt)
    _, v_gust, w_gust = self.get_sensor_gustflow(i_sensor, X, Vtas)
    return u, v + vf - v_gust, w + wf + w_gust
```
This modified function uses the principal of superposition to achieve the original logic.
It requires the same arguments in unchanged order and therefor has no discrepancies with the original LoadsKernel logic.
The required arguments are:
- i_sensor
- X
- Vtas
- Uf
- dUf_dt

## ./loadskernel/equations/common.py get_sensor_rigidflow()
The fundamental sensor wind field commponent, the rigidflow, is calculated by the new function get_sensor_rigidflow().
This function containts the original sub code and returns only the flow at the rigid position of the attached sensor.

```python
def get_sensor_rigidflow(self, i_sensor, X):
    # Returns the velocity field at the rigid position of the sensor
    u, v, w = self.PHIsensor_cg.dot(X[6:12])[self.sensorgrid['set'][i_sensor, 0:3]]  # velocity sensor attachment point
    return u, v, w
```
The required arguments are:
- i_sensor
- X

## ./loadskernel/equations/common.py get_sensor_flexibleflow()
The additional wind field due to deformation of the aircraft's structure is calculated by get_sensor_flexibleflow().
This function containts the original sub code and returns the additional wind components in v and w direction.

```python
def get_sensor_flexibleflow(self, i_sensor, X, Uf, dUf_dt):
    # Returns wind induced wind due to deformation of the aircrafts structure
    # additional wind from flexible deformation
    _, vf_1, wf_1 = np.cross(self.PHIf_sensor.T.dot(Uf)[self.sensorgrid['set'][i_sensor, (3, 4, 5)]],
                                X[6:9]).dot(self.PHIcg_norm[:3, :3])
    # additional wind from flexible velocity
    _, vf_2, wf_2 = self.PHIf_sensor.T.dot(dUf_dt)[self.sensorgrid['set'][i_sensor, 0:3]].dot(self.PHIcg_norm[:3, :3])
    return _, vf_1 + vf_2, wf_1 + wf_2
```
The required arguments are:
- i_sensor
- X
- Uf
- dUf_dt

## ./loadskernel/equations/common.py get_sensor_gustflow()
The get_sensor_gustflow() function checks if the simulation has an active gust wind field and returns the current v and w gust components at the sensor's position. If there is no gust activated, it returns a zero field in order to avoid simulation errors.

```python
def get_sensor_gustflow(self, i_sensor, X, Vtas):
    # Return gust field components
    if self.is_sim and 'gust' in self.simcase and self.simcase['gust']:
        # Eintauchtiefe in die Boe berechnen, analog zu gust()
        s_gust = (X[0] - self.sensorgrid['offset'][i_sensor, 0] - self.s0)
        # downwash der 1-cos Boe an der Sensorposition, analog zu gust()
        wj_gust = self.WG_TAS * 0.5 * (1 - np.cos(np.pi * s_gust / self.simcase['gust_gradient']))
        if s_gust <= 0.0:
            wj_gust = 0.0
        if s_gust > 2 * self.simcase['gust_gradient']:
            wj_gust = 0.0
        # Ausrichtung und Skalierung der Boe
        _, v_gust, w_gust = Vtas * wj_gust * np.dot(np.array([0, 0, 1]),
                                                    calc_drehmatrix(self.simcase['gust_orientation']
                                                                    / 180.0 * np.pi, 0.0, 0.0))
        return _, -v_gust, w_gust
    else:
        return 0, 0, 0
```
The required arguments are:
- i_sensor
- X
- Vtas

## Table of Arguments
| Argument | Description                                  |
|----------|----------------------------------------------|
| i_sensor | ID of the sensor in the sensor grid          |
| X        | Current state vector                         |
| Vtas     | Current True Air Speed                       |
| Uf       | Current modal displacement vector            |
| dUf_dt   | Current modal derivative desplacement vector |