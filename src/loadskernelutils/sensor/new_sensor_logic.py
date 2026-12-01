def get_sensor_rigidflow(self, i_sensor, X):
    # Returns the velocity field at the rigid position of the sensor
    u, v, w = self.PHIsensor_cg.dot(X[6:12])[self.sensorgrid['set'][i_sensor, 0:3]]  # velocity sensor attachment point
    return u, v, w

def get_sensor_flexibleflow(self, i_sensor, X, Uf, dUf_dt):
    # Returns wind induced wind due to deformation of the aircrafts structure
    # additional wind from flexible deformation
    _, vf_1, wf_1 = np.cross(self.PHIf_sensor.T.dot(Uf)[self.sensorgrid['set'][i_sensor, (3, 4, 5)]],
                                X[6:9]).dot(self.PHIcg_norm[:3, :3])
    # additional wind from flexible velocity
    _, vf_2, wf_2 = self.PHIf_sensor.T.dot(dUf_dt)[self.sensorgrid['set'][i_sensor, 0:3]].dot(self.PHIcg_norm[:3, :3])
    return _, vf_1 + vf_2, wf_1 + wf_2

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

def get_sensor_onflow(self, i_sensor, X, Vtas, Uf, dUf_dt):
    # Returns the real wind field at sensor position
    u, v, w = self.get_sensor_rigidflow(i_sensor, X)
    _, vf, wf = self.get_sensor_flexibleflow(i_sensor, X, Uf, dUf_dt)
    _, v_gust, w_gust = self.get_sensor_gustflow(i_sensor, X, Vtas)
    return u, v + vf - v_gust, w + wf + w_gust