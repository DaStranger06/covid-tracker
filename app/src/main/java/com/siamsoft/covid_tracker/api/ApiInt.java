package com.siamsoft.covid_tracker.api;

import java.util.List;

import retrofit2.Call;
import retrofit2.http.GET;

public interface ApiInt {


    static final String BASE_URL = "https://disease.sh/v3/covid-19/";

    @GET("countries")
    Call<List<Countd>> getCountd();
}
