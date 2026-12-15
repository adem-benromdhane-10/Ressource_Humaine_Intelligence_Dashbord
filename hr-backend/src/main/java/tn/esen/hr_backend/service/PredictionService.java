
package tn.esen.hr_backend.service;

import tn.esen.hr_backend.dto.PredictionRequest;
import tn.esen.hr_backend.dto.PredictionResponse;

import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

@Service
public class PredictionService {

    private final RestClient fastApiRestClient;

    public PredictionService(RestClient fastApiRestClient) {
        this.fastApiRestClient = fastApiRestClient;
    }

    public PredictionResponse predict(PredictionRequest request) {

        return fastApiRestClient.post()
                .uri("/predict")
                .contentType(MediaType.APPLICATION_JSON)
                .accept(MediaType.APPLICATION_JSON)
                .body(request)
                .retrieve()
                .body(PredictionResponse.class);
    }
}
